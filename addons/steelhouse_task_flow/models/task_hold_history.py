"""Hold history on the task form (owner 2026-12-10): every hold of the task - when it stopped, why, who,
when it was resumed, by whom, how many days it stood - read from the flow events that already feed the
report „შეჩერება და გაუქმება“ (sh.task.flow.event, kinds hold / resume). After a resume a green line
on the form says when and by whom, until the task is closed."""
from markupsafe import Markup

from odoo import api, fields, models, _


class ProjectTask(models.Model):
    _inherit = 'project.task'

    sh_hold_count = fields.Integer(compute='_compute_sh_hold_history')
    sh_hold_history = fields.Html(compute='_compute_sh_hold_history', sanitize=False)
    sh_resume_info = fields.Char(compute='_compute_sh_hold_history')

    def _sh_hold_rows(self):
        """[{'start', 'reason', 'by', 'end', 'end_by', 'days'}] oldest first; dates in the user's time zone."""
        self.ensure_one()
        events = self.env['sh.task.flow.event'].sudo().search(
            [('task_id', '=', self.id), ('kind', 'in', ('hold', 'resume'))], order='date, id')
        today = fields.Date.context_today(self)
        day = lambda dt: fields.Datetime.context_timestamp(self, dt).date()
        rows, open_row = [], None
        for ev in events:
            if ev.kind == 'hold' and not open_row:
                open_row = {'start': day(ev.date), 'reason': (ev.reason or '').strip(), 'by': ev.user_id.name or '',
                            'end': False, 'end_by': ''}
                rows.append(open_row)
            elif ev.kind == 'resume' and open_row:
                open_row.update(end=day(ev.date), end_by=ev.user_id.name or '')
                open_row = None
        for r in rows:
            r['days'] = ((r['end'] or today) - r['start']).days
        return rows

    @api.depends('stage_id')
    def _compute_sh_hold_history(self):
        fmt = lambda d: d.strftime('%d.%m.%Y')
        for task in self:
            rows = task._origin._sh_hold_rows() if task._origin.id else []
            task.sh_hold_count = len(rows)
            task.sh_resume_info = False
            if not rows:
                task.sh_hold_history = False
                continue
            last = rows[-1]
            if last['end']:
                task.sh_resume_info = _("განახლდა %(d)s · იდგა %(n)s დღე · განაახლა %(who)s",
                                        d=fmt(last['end']), n=last['days'], who=last['end_by'] or '-')
            head = Markup('<tr><th>შეჩერდა</th><th>მიზეზი</th><th>ვინ შეაჩერა</th><th>განახლდა</th>'
                          '<th>ვინ განაახლა</th><th>დღე</th></tr>')
            body = Markup('').join(
                Markup('<tr><td class="text-nowrap">%s</td><td>%s</td><td>%s</td><td class="text-nowrap">%s</td>'
                       '<td>%s</td><td>%s</td></tr>') % (
                    fmt(r['start']), r['reason'] or '-', r['by'] or '-',
                    fmt(r['end']) if r['end'] else Markup('<span class="o_sh_hold_now">ჯერ შეჩერებულია</span>'),
                    r['end_by'] or '-', r['days'])
                for r in reversed(rows))
            total = sum(r['days'] for r in rows)
            task.sh_hold_history = Markup(
                '<div class="o_sh_hold_hist"><div class="o_sh_hold_hist_title">⏸ შეჩერების ისტორია '
                '<small>· %s-ჯერ, სულ %s დღე</small></div><div class="table-responsive">'
                '<table class="table table-sm mb-0"><thead>%s</thead><tbody>%s</tbody></table></div></div>') % (
                len(rows), total, head, body)
