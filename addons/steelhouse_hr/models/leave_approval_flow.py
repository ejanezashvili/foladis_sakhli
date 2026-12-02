"""Who approves a time off request (HR's process, Docs/HR "შვებულების პროცესი", 2026-11-20):

- first approval ("პირველი დამტკიცება"): the head(s) of the employee's unit right under the company
  (2026-11-24: not the heads of the boxes inside it) - equal heads all approve;
- 2026-12-02 (D-22): the card's "შვებულების დამმტკიცებლები" list, filled by HR, wins over everything below:
  those people (all of them) give the first approval, then the type's responsible; when the list is only the
  final approver himself, one approval is enough; empty list - the rules below;
- the employee card's time off approver ("სამუშაო ინფორმაცია" - "დამმტკიცებლები" - "შვებულება"), set by
  HR in advance, wins when it is someone outside the chart's heads (e.g. მარიამ პაპაშვილი -> სოფიკო ერაძე);
  an employee without a head is approved by that person; nobody there -> the request is not created
  ("მიმართეთ HR-ს");
- when the first approvers are the final approver himself (the department heads right under
  "ფოლადის სახლი", the founders' own time off, or the card says ზეზვა): one approval is enough;
- second approval ("მეორე დამტკიცება"): only the time off type's responsible (the founder);
- HR officers no longer approve just because of their rights (they see every request);
  a system administrator still can (until the launch).
"""
from odoo import _, api, fields, models
from odoo.exceptions import UserError


class ResCompany(models.Model):
    _inherit = 'res.company'

    # no longer used (HR sets the approver on the employee card in advance); kept for the column
    sh_hr_user_id = fields.Many2one('res.users', string='HR (შვებულებები)')


class HrLeave(models.Model):
    _inherit = 'hr.leave'

    sh_no_head = fields.Boolean(compute='_compute_sh_no_head')
    sh_approval_path = fields.Char(
        string='დაამტკიცებს', compute='_compute_sh_approval_path',
        help="ვინ დაამტკიცებს ამ მოთხოვნას: პირველი და (ორსაფეხურიანზე) მეორე დამტკიცება.")
    # 2026-11-27 (user): whoever approves a request sees it - the first approvers are kept on the request
    # (the unit's head, e.g. სოფიკო ერაძე, is often not a head in the chart above the employee, so the chart
    # rules did not show it to her); read by the record rule `rule_hr_leave_approver` and "Waiting For Me"
    sh_stage1_user_ids = fields.Many2many(
        'res.users', 'sh_hr_leave_stage1_user_rel', 'leave_id', 'user_id', string='პირველი დამტკიცება',
        copy=False, readonly=True)

    @api.depends('employee_id')
    def _compute_sh_no_head(self):
        for leave in self:
            employee = leave.employee_id.sudo()
            leave.sh_no_head = (bool(employee) and not employee.sh_leave_approver_ids
                                and not employee._sh_heads() and not leave._sh_is_founder())

    @api.depends('employee_id', 'holiday_status_id', 'state')
    def _compute_sh_approval_path(self):
        for leave in self:
            leave.sh_approval_path = leave._sh_approval_text()

    # ------------------------------------------------------------------ who approves
    def _sh_final_users(self):
        # archived users count too (else an archived founder would fall back to the first step)
        return self.sudo().with_context(active_test=False).holiday_status_id.responsible_ids

    def _sh_is_founder(self):
        """The employee heads a top-level department and has no head himself."""
        employee = self.employee_id.sudo()
        return bool(employee) and not employee._sh_heads() and bool(self.env['hr.department'].sudo().search_count(
            [('parent_id', '=', False), ('manager_ids', 'in', employee.ids)]))

    @api.model
    def _sh_unit_heads(self, employee):
        """2026-11-24 (user): time off is approved by the head(s) of the unit right under the company
        ("ფინანსების დეპარტამენტი" - სოფიკო, "Call ცენტრი" - ანა + ნათია, ...) for everyone in it, sub-units
        included; the heads of the boxes inside (მთავარი ბუღალტრები, ანალიტიკა, ...) do not approve.
        Returns (unit heads, every head on the way up - to tell a card approver that only followed the chart)."""
        dept = employee.department_id
        chain = self.env['hr.employee']
        top = self.env['hr.department']
        while dept:
            chain |= dept.manager_ids
            if dept.parent_id and not dept.parent_id.parent_id:
                top = dept
            dept = dept.parent_id
        # the head of any unit right under the company (also when he sits elsewhere, e.g. მამუკა ივანაშვილი -
        # ბალასტი, in ავტოპარკი): the company's heads, like every unit head
        Dept = self.env['hr.department'].sudo()
        led = Dept.search([('manager_ids', 'in', employee.ids), ('parent_id', '!=', False),
                           ('parent_id.parent_id', '=', False)], limit=1)
        if led:
            return led.parent_id.manager_ids - employee, chain | led.manager_ids
        heads = top.manager_ids if top and employee not in top.manager_ids else self.env['hr.employee']
        return heads, chain

    def _sh_stage1_users(self):
        """First approvers (also before the request is saved; a head on leave -> his deputy)."""
        employee = self.employee_id.sudo()
        final = self._sh_final_users()
        explicit = employee.sh_leave_approver_ids
        if explicit:
            # HR's list on the card (D-22): exactly these people, a person on leave -> his deputy
            return self._sh_with_deputies(explicit, employee)
        if self.validation_type == 'both' and self._sh_is_founder():
            return final
        unit_heads, chain = self._sh_unit_heads(employee)
        # a unit's own head (and anyone right under the company): the company heads, as before
        heads = (unit_heads - employee).user_id or employee._sh_heads().user_id
        card = employee.leave_manager_id
        # the card's approver counts only when HR set someone outside the chart's heads (e.g. სოფიკო ერაძე
        # for მარიამ პაპაშვილი); Odoo fills it with the direct (box) head by itself
        if card and card in chain.user_id:
            card = self.env['res.users']
        if self.sh_no_head or (card and card not in heads):
            base = card
        else:
            base = heads or card
        result = self._sh_with_deputies(base, employee)
        if self.validation_type == 'both' and result & final:
            return result & final
        return result

    def _sh_with_deputies(self, users, employee):
        """The approvers, each one on leave today replaced by his deputy."""
        result = self.env['res.users']
        for user in users:
            head = user.sudo().employee_id
            absence = head and head._sh_current_absence()
            deputy = absence and absence._sh_deputy_for(employee)
            result |= deputy.user_id if deputy and deputy.user_id and deputy != employee else user
        return result

    def _sh_single_final(self, user):
        """One approval is enough: the first approvers are the final approver himself."""
        final = self._sh_final_users()
        first = self._sh_stage1_users()
        return user in final and bool(first) and first <= final

    def _get_responsible_for_approval(self):
        responsible = super()._get_responsible_for_approval()
        if self.validation_type == 'manager' or (self.validation_type == 'both' and self.state == 'confirm'):
            responsible = self._sh_stage1_users()
            if self.state == 'confirm' and not self.env.context.get('sh_all_heads'):
                responsible -= self.sudo().sh_head_approved_user_ids
        elif self.validation_type == 'both' and self.state == 'validate1':
            responsible = self._sh_final_users() or responsible
        return responsible

    def _sh_approval_text(self):
        self.ensure_one()
        if not self.employee_id or not self.holiday_status_id:
            return False
        names = lambda users: ", ".join(users.mapped('name')) or '-'
        kind = self.validation_type
        if kind == 'no_validation':
            return "დამტკიცება არ სჭირდება"
        final = self._sh_final_users()
        if kind == 'hr':
            return names(final) if final else "HR"
        first = self._sh_stage1_users()
        if not first:
            return "დამმტკიცებელი არ არის მითითებული - მიმართეთ HR-ს"
        if kind == 'both' and first <= final:
            return "%s (ერთი დასტურით)" % names(first)
        if kind == 'manager':
            return names(first)
        return "1. %s → 2. %s" % (names(first), names(final) if final else "HR")

    def _check_double_validation_rules(self, employees, state):
        """Odoo: only time off officers give the last approval; here the founder too, on his requests."""
        user = self.env.user
        if state == 'validate' and self and all(user in leave._sh_final_users() for leave in self):
            return
        return super()._check_double_validation_rules(employees, state)

    def _sh_user_can_approve(self, user):
        """Same rule for the button, the check and the counter."""
        self.ensure_one()
        if user.has_group('base.group_system'):
            return self.state in ('confirm', 'validate1')
        if self.validation_type == 'hr':
            # approved directly by the type's responsible (e.g. compensatory days - the founder)
            final = self._sh_final_users()
            if not final:
                return None
            return self.state == 'confirm' and user in final
        if self.validation_type not in ('manager', 'both'):
            return None   # other types: Odoo's own rule
        if self.state == 'confirm':
            required = self.sudo().with_context(sh_all_heads=True)._get_responsible_for_approval()
            return user in required and user not in self.sudo().sh_head_approved_user_ids
        if self.state == 'validate1':
            return user in self._sh_final_users()
        return False

    def _get_next_states_by_state(self):
        """Odoo lets only time off officers give the last approval of a two-step request: the founder
        (the type's responsible) gets it too."""
        result = super()._get_next_states_by_state()
        if self.validation_type == 'both' and self.env.user in self._sh_final_users():
            result['validate1'].update({'validate', 'refuse'})
        return result

    # Odoo 19: "can_approve" = the first approval (confirm -> validate1 of a two-step type),
    # "can_validate" = the last one (validate1 -> validate, or confirm -> validate of a one-step type)
    def _sh_refused_locked(self, user):
        """A refused request is not approved straight away (it would skip the heads and the founder):
        it goes back to "to approve" first; only a system administrator may approve it directly."""
        return self.state == 'refuse' and not user.has_group('base.group_system')

    def _compute_can_approve(self):
        super()._compute_can_approve()
        user = self.env.user
        for leave in self.filtered(lambda l: l._sh_refused_locked(user)):
            leave.can_approve = False
        for leave in self.filtered(lambda l: l.state in ('confirm', 'validate1')):
            allowed = leave._sh_user_can_approve(user)
            if allowed is None:
                continue
            leave.can_approve = bool(allowed) and leave.state == 'confirm' and leave.validation_type == 'both'

    def _compute_can_validate(self):
        super()._compute_can_validate()
        user = self.env.user
        for leave in self.filtered(lambda l: l._sh_refused_locked(user)):
            leave.can_validate = False
        for leave in self.filtered(lambda l: l.state in ('confirm', 'validate1')):
            allowed = leave._sh_user_can_approve(user)
            if allowed is None:
                continue
            last_step = leave.state == 'validate1' or leave.validation_type in ('manager', 'hr')
            leave.can_validate = bool(allowed) and last_step

    def action_approve(self, check_state=True):
        user = self.env.user
        if check_state and not self.env.su:
            for leave in self:
                if leave._sh_refused_locked(user):
                    raise UserError(_("უარყოფილი მოთხოვნა ჯერ „დასამტკიცებელზე“ უნდა დაბრუნდეს - მერე ჩვეულებრივ გზას გაივლის."))
                if leave.state in ('confirm', 'validate1') and leave._sh_user_can_approve(user) is False:
                    if leave.state == 'validate1':
                        raise UserError(_("მეორე დამტკიცება შეუძლია მხოლოდ: %s",
                                          ", ".join(leave._sh_final_users().mapped('name')) or '-'))
                    raise UserError(_("ამ მოთხოვნის დამტკიცება თქვენ არ შეგიძლიათ."))
        res = super().action_approve(check_state)
        # the final approver was also the first one: one approval is enough
        once = self.filtered(lambda l: l.state == 'validate1' and l._sh_single_final(user))
        if once:
            once.action_approve(check_state)
        return res

    @api.model
    def sh_waiting_for_me_count(self):
        user = self.env.user
        res = super().sh_waiting_for_me_count()
        leaves = self.sudo().search([('state', 'in', ['confirm', 'validate1']),
                                     ('validation_type', 'in', ['manager', 'both']),
                                     ('employee_id.user_id', '!=', user.id)])
        mine = sum(1 for leave in leaves if leave._sh_user_can_approve(user))
        if res == -1 and not mine:
            return -1
        return mine

    # ------------------------------------------------------------------ nobody to approve
    def _sh_check_has_approver(self):
        for leave in self:
            if (leave.state == 'confirm' and leave.validation_type in ('manager', 'both')
                    and leave.employee_id and not leave._sh_stage1_users()):
                raise UserError(_("%s: ბარათზე შვებულების დამმტკიცებელი არ არის მითითებული - მიმართეთ HR-ს "
                                  "(ბარათი: „სამუშაო ინფორმაცია“ - „დამმტკიცებლები“ - „შვებულება“).",
                                  leave.employee_id.name))

    def _sh_store_approvers(self):
        """Keep the first approvers on the request (added, never removed: who approved keeps seeing it)."""
        for leave in self.sudo():
            if not leave.employee_id or leave.validation_type not in ('manager', 'both'):
                continue
            users = leave._sh_stage1_users()
            if users - leave.sh_stage1_user_ids:
                leave.sh_stage1_user_ids = [(4, u.id) for u in users]

    @api.model_create_multi
    def create(self, vals_list):
        leaves = super().create(vals_list)
        leaves._sh_check_has_approver()
        leaves._sh_store_approvers()
        return leaves

    def write(self, vals):
        res = super().write(vals)
        if 'employee_id' in vals or 'holiday_status_id' in vals:
            self._sh_check_has_approver()
        if {'employee_id', 'holiday_status_id', 'state'} & set(vals):
            self._sh_store_approvers()
        return res


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    # the employee's time off requests - only for the allocation rule `rule_hr_leave_allocation_approver_read`
    # (whoever approves his time off sees his days balance); no column
    sh_leave_ids = fields.One2many('hr.leave', 'employee_id', string='შვებულებები')
    # D-22 (2026-12-02): HR names the first approvers of this employee's time off by hand; Odoo's own
    # "შვებულება" approver is one person and is rewritten whenever the manager changes, so it cannot say this
    sh_leave_approver_ids = fields.Many2many(
        'res.users', 'sh_hr_employee_leave_approver_rel', 'employee_id', 'user_id',
        string='შვებულების დამმტკიცებლები', groups='hr.group_hr_user',
        domain=[('share', '=', False)],
        help="შეავსეთ მხოლოდ მაშინ, როცა სტრუქტურით გამოთვლილი დამმტკიცებელი არ გამოდგება. "
             "ჩაწერილი ადამიანები (ყველა) ამტკიცებენ პირველ საფეხურზე, შემდეგ - დირექტორის ასისტენტი. "
             "თუ აქ მხოლოდ დირექტორის ასისტენტია - საკმარისია ერთი დასტური. ცარიელი - სტრუქტურის მიხედვით.")
    # D-22: the card shows the result, so HR does not have to work it out from three fields
    sh_leave_approval_path = fields.Char(
        string='ახლა ამტკიცებს', compute='_compute_sh_leave_approval_path', groups='hr.group_hr_user',
        help="ვინ დაამტკიცებს ამ თანამშრომლის შვებულებას (ორსაფეხურიან ტიპზე). ცვლილების შემდეგ განახლდება შენახვისას.")

    @api.depends('sh_leave_approver_ids', 'department_id', 'parent_id', 'leave_manager_id')
    def _compute_sh_leave_approval_path(self):
        leave_type = self.env['hr.leave.type'].sudo().search(
            [('leave_validation_type', '=', 'both'), ('responsible_ids', '!=', False)], limit=1)
        Leave = self.env['hr.leave'].sudo()
        for employee in self:
            if not employee._origin.id or not leave_type:
                employee.sh_leave_approval_path = False
                continue
            employee.sh_leave_approval_path = Leave.new(
                {'employee_id': employee._origin.id, 'holiday_status_id': leave_type.id})._sh_approval_text()


class HrLeaveAllocation(models.Model):
    _inherit = 'hr.leave.allocation'

    def _sh_final_users(self):
        return self.sudo().with_context(active_test=False).holiday_status_id.responsible_ids

    def _sh_user_can_approve(self, user):
        """Days requests of a type approved "by HR" with a responsible set (compensatory days): only the
        responsible (the founder) or a system administrator; other cases - Odoo's own rule."""
        self.ensure_one()
        if self.state not in ('confirm', 'validate1'):
            return None
        if user.has_group('base.group_system'):
            return True
        final = self._sh_final_users()
        if self.validation_type != 'hr' or not final:
            return None
        return user in final

    def _compute_can_approve(self):
        super()._compute_can_approve()
        for allocation in self:
            allowed = allocation._sh_user_can_approve(self.env.user)
            if allowed is False:
                allocation.can_approve = False

    def _compute_can_validate(self):
        super()._compute_can_validate()
        for allocation in self:
            allowed = allocation._sh_user_can_approve(self.env.user)
            if allowed is False:
                allocation.can_validate = False

    def action_approve(self):
        if not self.env.su:
            for allocation in self:
                if allocation._sh_user_can_approve(self.env.user) is False:
                    raise UserError(_("ამ მოთხოვნის დამტკიცება შეუძლია მხოლოდ: %s",
                                      ", ".join(allocation._sh_final_users().mapped('name'))))
        return super().action_approve()
