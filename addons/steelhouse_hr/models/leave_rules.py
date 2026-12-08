"""Company time off rules (Steel House):

- a time off type can be counted in calendar days (weekends and public holidays included),
  e.g. unpaid leave; paid leave keeps Odoo's working-day count;
- a time off type can ignore mandatory working days (sick leave, business trip);
- quarterly days: a type gives N days for every 3 months counted from each employee's own
  start date; unused days are lost when the quarter ends (the allocation expires). The current
  quarter and the next ones within a year are given ahead (2026-12-08), so a request for a later
  quarter takes that quarter's days; a request across two quarters takes each part from its own.
  Periods (HR, 2026-11-20): the first one is start .. start + 3 months (that day included), every
  next one starts the day after: 01.07-01.10, 02.10-01.01, 02.01-01.04 ...; a new employee's start
  is the hire date + 6 months.
"""
from datetime import timedelta

from dateutil.relativedelta import relativedelta

from odoo import api, fields, models


class HrLeaveType(models.Model):
    _inherit = 'hr.leave.type'

    sh_calendar_days = fields.Boolean(
        string='კალენდარული დღეებით',
        help="ხანგრძლივობა ითვლება კალენდარული დღეებით - შაბათ-კვირა და უქმეებიც შედის "
             "(მაგ. ანაზღაურების გარეშე შვებულება). გამორთულისას - სამუშაო დღეებით.")
    sh_ignore_mandatory_days = fields.Boolean(
        string='სავალდებულო დღეები არ ეხება',
        help="ამ ტიპის მოთხოვნა სავალდებულო სამუშაო დღეებზეც შეიძლება (მაგ. ავადმყოფობა, მივლინება).")
    sh_quarter_days = fields.Float(
        string='დღეები კვარტალში', digits=(16, 1),
        help="თუ მითითებულია: ყოველ თანამშრომელს, ვისაც „კვარტლის ათვლის თარიღი“ აქვს, ყოველ 3 თვეში "
             "ავტომატურად ეძლევა ამდენი დღე; კვარტლის ბოლოს გამოუყენებელი იწვის.")


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    sh_quarter_start = fields.Date(
        string='შვებულების კვარტლის ათვლა', groups='hr.group_hr_user',
        help="პირველი საშვებულებო პერიოდის პირველი დღე (ახალ თანამშრომელს - აყვანიდან 6 თვის შემდეგ). "
             "პერიოდი 3 თვეა, ბოლო დღის ჩათვლით; შემდეგი იწყება მეორე დღიდან.")
    sh_quarter_next_day = fields.Boolean(
        string='ათვლის დღე წინა პერიოდს ეკუთვნის', groups='hr.group_hr_user',
        help="ჩართულია, თუ ათვლის თარიღი წინა პერიოდის ბოლო დღეა (მოქმედი თანამშრომელი) - "
             "პირველი პერიოდი მაშინ მეორე დღიდან იწყება.")

    @api.model_create_multi
    def create(self, vals_list):
        employees = super().create(vals_list)
        # a new employee: the first time off period starts 6 months after the hire date
        for employee, vals in zip(employees, vals_list):
            if not vals.get('sh_quarter_start'):
                hired = employee.sudo().date_start or fields.Date.context_today(self)
                employee.sudo().sh_quarter_start = hired + relativedelta(months=6)
        return employees


class HrLeaveAllocation(models.Model):
    _inherit = 'hr.leave.allocation'

    sh_quarter_start = fields.Date(
        string='კვარტლის დასაწყისი', readonly=True, index=True, copy=False,
        help="ავტომატურად შექმნილი კვარტლის მინიჭება - რომელი კვარტლისაა.")

    @api.model
    def _sh_quarter_bounds(self, anchor, today, next_day=False):
        """The period (start, end) of `anchor`'s 3-month cycle that contains `today`: the first one is
        anchor .. anchor + 3 months (or from the next day when the anchor ends the previous period),
        then always from the day after the previous end."""
        if not anchor or anchor + timedelta(days=1 if next_day else 0) > today:
            return None, None
        step = 0
        while anchor + relativedelta(months=3 * (step + 1)) < today:
            step += 1
        if step:
            start = anchor + relativedelta(months=3 * step) + timedelta(days=1)
        else:
            start = anchor + timedelta(days=1 if next_day else 0)
        end = anchor + relativedelta(months=3 * (step + 1))
        return start, end

    @api.model
    def _sh_next_quarters(self, anchor, today, next_day=False, count=4):
        """The periods (start, end) a request can already use (2026-12-08): the current one (or the
        first one when it has not started yet) and the next ones that start within one year, at most
        `count`."""
        first = anchor + timedelta(days=1 if next_day else 0)
        day = max(today, first)
        horizon = today + relativedelta(years=1)
        periods = []
        while len(periods) < count:
            start, end = self._sh_quarter_bounds(anchor, day, next_day)
            if not start or start >= horizon:
                break
            periods.append((start, end))
            day = end + timedelta(days=1)
        return periods

    @api.model
    def _sh_sync_quarter_allocations(self, today=None):
        """Daily: give every employee with a quarter start date the days of the current quarter and
        of the next ones within a year (so a request for a later quarter takes that quarter's days)
        for each time off type that has "days per quarter". Already created quarters are left as
        they are (their days can be corrected by hand, e.g. for the balance given by the company)."""
        today = today or fields.Date.context_today(self)
        types = self.env['hr.leave.type'].sudo().search([('sh_quarter_days', '>', 0)])
        if not types:
            return
        employees = self.env['hr.employee'].sudo().search([('sh_quarter_start', '!=', False)])
        Allocation = self.sudo()
        for leave_type in types:
            for employee in employees:
                if leave_type.company_id and employee.company_id != leave_type.company_id:
                    continue
                periods = self._sh_next_quarters(employee.sh_quarter_start, today,
                                                 employee.sh_quarter_next_day)
                # the current quarter given by hand (start date set to its end): it is one of the 4
                if periods and periods[0][0] > today and Allocation.search_count([
                        ('employee_id', '=', employee.id), ('holiday_status_id', '=', leave_type.id),
                        ('state', '=', 'validate'), ('date_from', '<=', today), ('date_to', '>=', today)]):
                    periods = periods[:3]
                for start, end in periods:
                    if Allocation.search_count([('employee_id', '=', employee.id),
                                                ('holiday_status_id', '=', leave_type.id),
                                                ('sh_quarter_start', '=', start)]):
                        continue
                    allocation = Allocation.create({
                        'name': "%s - კვარტალი %s - %s" % (
                            leave_type.name, start.strftime('%d.%m.%Y'), end.strftime('%d.%m.%Y')),
                        'employee_id': employee.id,
                        'holiday_status_id': leave_type.id,
                        'allocation_type': 'regular',
                        'number_of_days': leave_type.sh_quarter_days,
                        'date_from': start,
                        'date_to': end,
                        'sh_quarter_start': start,
                    })
                    allocation._action_validate()


class HrLeave(models.Model):
    _inherit = 'hr.leave'

    def _get_durations(self, check_leave_type=True, resource_calendar=None):
        result = super()._get_durations(check_leave_type=check_leave_type, resource_calendar=resource_calendar)
        for leave in self:
            if not (leave.holiday_status_id.sh_calendar_days and leave.request_date_from
                    and leave.request_date_to):
                continue
            # a few hours within one day stay as Odoo counts them
            if leave.request_unit_hours and leave.request_date_from == leave.request_date_to:
                continue
            days = (leave.request_date_to - leave.request_date_from).days + 1
            if leave.request_unit_half:
                if leave.request_date_from_period == 'pm':
                    days -= 0.5
                if leave.request_date_to_period == 'am':
                    days -= 0.5
            days = max(0, days)
            calendar = resource_calendar or leave.resource_calendar_id
            hours_per_day = (calendar.hours_per_day if calendar else 0) or 8
            result[leave.id] = (days, days * hours_per_day)
        return result

    @api.depends('date_from', 'date_to', 'holiday_status_id')
    def _compute_has_mandatory_day(self):
        super()._compute_has_mandatory_day()
        for leave in self:
            if leave.holiday_status_id.sh_ignore_mandatory_days:
                leave.has_mandatory_day = False
