"""Handing a task over: the main responsible is changed right in the field "მთავარი პასუხისმგებელი"
- for instance when he was chosen by mistake. Choosing another person opens a dialog that asks
for the reason (static/src/task_handover); a change made on a form without a reason is refused.

- Who may: the current main responsible, an assignee, a reviewer or an administrator. An assignee
  may change this one field only (the rest of the task stays locked - task_edit_lock.py).
- The former responsible stops seeing the task - unless he still takes part in the job (assignee,
  reviewer, creator, another step) - and leaves its shared chat.
- Assignees ("შემსრულებლები") changed on the form by those who may edit the task: the reason is
  asked at once in the same dialog (widget "sh_assignees"; changed elsewhere - when the task is saved;
  a task that had no assignees - no reason), and the change is logged
  the same way (kind "assignee": one row per person taken off / put on).
- Every change of the main responsible, whichever way it was made, is kept in
  `steelhouse.task.responsible.change` (who, when, from whom, to whom, why): the report
  "რეპორტინგი - პასუხისმგებლის ცვლილებები". Setting the first responsible is not a change.
"""
from markupsafe import Markup

from odoo import _, api, fields, models
from odoo.exceptions import UserError


class TaskResponsibleChange(models.Model):
    _name = 'steelhouse.task.responsible.change'
    _description = 'პასუხისმგებლის / შემსრულებლის ცვლილება'
    _order = 'date desc, id desc'
    _rec_name = 'task_id'

    task_id = fields.Many2one('project.task', string='დავალება', required=True, ondelete='cascade', index=True)
    project_id = fields.Many2one(related='task_id.project_id', string='დეპარტამენტი', store=True, index=True)
    date = fields.Datetime('როდის', required=True, default=fields.Datetime.now, index=True)
    user_id = fields.Many2one('res.users', string='ვინ შეცვალა', index=True)
    old_user_id = fields.Many2one('res.users', string='ვისგან', index=True)
    new_user_id = fields.Many2one('res.users', string='ვისზე', index=True)
    reason = fields.Text('მიზეზი')
    kind = fields.Selection([('responsible', 'მთავარი პასუხისმგებელი'), ('assignee', 'შემსრულებელი')],
                            string='რა შეიცვალა', required=True, default='responsible', index=True)


class ProjectTask(models.Model):
    _inherit = 'project.task'

    sh_can_handover = fields.Boolean(compute='_compute_sh_can_handover')
    # filled in the dialog and sent with the save; kept in the change log, not on the task
    sh_handover_reason = fields.Char('გადაწერის მიზეზი', store=False)

    def _sh_can_handover(self):
        self.ensure_one()
        return self._sh_can_edit() or self.env.user in self.user_ids

    @api.depends('sh_responsible_id', 'reviewer_ids', 'user_ids')
    @api.depends_context('uid')
    def _compute_sh_can_handover(self):
        for task in self:
            # a task that is not saved yet: whoever creates it chooses the responsible.
            # Asked of the saved task: on the form the answer must not change while the field is
            # being edited (a field that turns read-only is left out of the save).
            origin = task._origin
            task.sh_can_handover = not origin.id or origin._sh_can_handover()

    def _sh_handover(self, new_user):
        """Give the task to `new_user`. Runs as superuser after the check: the one who hands the
        task over may lose sight of it in the middle of the save."""
        self.ensure_one()
        if not self._sh_can_handover():
            raise UserError(_("მთავარი პასუხისმგებლის შეცვლა შეუძლია მხოლოდ მთავარ პასუხისმგებელს, "
                              "შემსრულებელს, შემმოწმებელს ან ადმინისტრატორს."))
        task = self.sudo()
        if new_user.share or not new_user.active:
            raise UserError(_("აირჩიეთ თანამშრომელი."))
        task.write({'sh_responsible_id': new_user.id})

    def _sh_leave_chat(self, user):
        """The former responsible leaves the shared chat when he is no longer on the task."""
        self.ensure_one()
        task = self.sudo()
        channel = task.sh_channel_id
        if channel and user.partner_id not in task._sh_chat_partners():
            channel.channel_member_ids.filtered(lambda m: m.partner_id == user.partner_id).unlink()

    def web_save(self, vals, specification, *args, **kwargs):
        """The field changed on the form: the reason is required, and the new responsible is set
        apart from the rest of the save - an assignee may change nothing else, and the one who
        gives the task away may no longer be allowed to read it back."""
        vals = dict(vals)
        reason = (vals.pop('sh_handover_reason', None) or '').strip()
        new_id = vals.get('sh_responsible_id')
        old = self.sudo().sh_responsible_id if len(self) == 1 else self.env['res.users']
        counted = len(self) == 1 and not self.is_template and self.project_id
        handover = bool(len(self) == 1 and new_id and new_id != old.id)
        # the form sends only what was changed
        if counted and not reason and ((handover and old) or ('user_ids' in vals and self.sudo().user_ids)):
            raise UserError(_("პასუხისმგებლის ან შემსრულებლის შესაცვლელად მიუთითეთ მიზეზი "
                              "(გახსენით დავალება და იქ შეცვალეთ)."))
        task = self.with_context(sh_handover_reason=reason) if counted and reason else self
        if not handover:
            return super(ProjectTask, task).web_save(vals, specification, *args, **kwargs)
        if self._sh_is_edit_admin():
            return super(ProjectTask, task).web_save(vals, specification, *args, **kwargs)
        vals.pop('sh_responsible_id')
        res = super(ProjectTask, task).web_save(vals, specification, *args, **kwargs)
        task._sh_handover(self.env['res.users'].browse(new_id))
        if kwargs.get('next_id'):
            return res
        # no longer mine: shown once more as saved; it is gone from my lists after that
        task = self if self.has_access('read') else self.sudo()
        return task.web_read(specification)

    def write(self, vals):
        if 'sh_handover_reason' in vals:
            vals = {k: v for k, v in vals.items() if k != 'sh_handover_reason'}
        before, assignees = {}, {}
        if 'sh_responsible_id' in vals:
            before = {t.id: t.sh_responsible_id for t in self.sudo()}
        if 'user_ids' in vals:
            assignees = {t.id: t.user_ids for t in self.sudo()}
        res = super().write(vals)
        if before or assignees:
            Change = self.env['steelhouse.task.responsible.change'].sudo()
            reason = self.env.context.get('sh_handover_reason') or False
            for task in self.sudo():
                if task.is_template or not task.project_id:
                    continue
                old = before.get(task.id)
                if old and old != task.sh_responsible_id:
                    Change.create({'task_id': task.id, 'user_id': self.env.uid, 'old_user_id': old.id,
                                   'new_user_id': task.sh_responsible_id.id, 'reason': reason})
                    task._sh_leave_chat(old)
                    new = task.sh_responsible_id
                    if new and new != self.env.user:  # told who gave him the task and why
                        label = '%s%s' % (task.sh_number and task.sh_number + ' ' or '', task.name)
                        task.message_notify(
                            partner_ids=new.partner_id.ids,
                            subject=_("თქვენ გახდით მთავარი პასუხისმგებელი: %s", label),
                            body=Markup("%s<br/>%s") % (
                                _("%(who)s-მა დავალება „%(task)s“ თქვენ გადმოგაწერათ.",
                                  who=self.env.user.name, task=label),
                                _("მიზეზი: %s", reason or '-')))
                was = assignees.get(task.id)
                if was and was != task.user_ids:
                    off, on = (was - task.user_ids).ids, (task.user_ids - was).ids
                    for i in range(max(len(off), len(on))):
                        Change.create({'task_id': task.id, 'user_id': self.env.uid, 'kind': 'assignee',
                                       'old_user_id': off[i] if i < len(off) else False,
                                       'new_user_id': on[i] if i < len(on) else False, 'reason': reason})
        return res
