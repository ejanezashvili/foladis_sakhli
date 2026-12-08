"""A reviewer who sends the task to review confirms it at the same time (D-36).

Rule: when a person who is one of the task's reviewers („შემმოწმებელი“) marks it done - the form's
"✔ შესრულებულია", the switch on a step card, or the card moved to „შემოწმებაზე“ - the task does
not wait in „დადასტურებები“ for the same person: it goes on to „დასრულებული“ at once, with a note in
the chatter. The task still passes through „შემოწმებაზე“ (same checks, same history), and every other
rule of „დასრულებული“ stays (open steps / sub-tasks, the reviewer check). A task whose reviewers are
other people is not touched.
"""
from markupsafe import Markup

from odoo import _, fields, models

CLOSED = ('1_done', '1_canceled')


class ProjectTask(models.Model):
    _inherit = 'project.task'

    def _sh_is_own_reviewer(self):
        self.ensure_one()
        return not self.env.su and not self.is_template and self.env.user in self.sudo().reviewer_ids

    def _sh_self_confirm(self):
        """Tasks in review whose reviewer is the current user: confirmed right away."""
        user = self.env.user
        for task in self:
            me = task.sudo()
            if me.stage_id.sh_kind != 'review' or me.state in CLOSED or not task._sh_is_own_reviewer():
                continue
            stage = me._sh_stage_of_kind('done')
            if not stage:
                continue
            me.with_context(sh_final_given=True, sh_self_review=True).write({
                'stage_id': stage.id, 'sh_done_user_id': user.id, 'sh_done_date': fields.Datetime.now()})
            me.message_post(
                body=Markup('✔ <b>%s</b>') % _("დადასტურდა ავტომატურად - %s თავად არის შემმოწმებელი", user.name),
                author_id=user.partner_id.id, message_type='notification', subtype_xmlid='mail.mt_note')

    def write(self, vals):
        entering = self.browse()
        ctx = self.env.context
        if vals.get('stage_id') and not ctx.get('sh_flow_internal') and not ctx.get('sh_self_review'):
            if self.env['project.task.type'].browse(vals['stage_id']).sh_kind == 'review':
                entering = self.filtered(lambda t: t.stage_id.sh_kind != 'review')
        res = super().write(vals)
        if entering:
            entering._sh_self_confirm()
        return res

    def sh_chain_toggle_done(self, task_id):
        res = super().sh_chain_toggle_done(task_id)
        self.env['project.task'].browse(task_id)._sh_self_confirm()
        return res

    def _sh_ap_notify(self):
        # sent by one of its own reviewers: it is confirmed in the same step, nobody has to decide
        if self._sh_is_own_reviewer():
            return
        return super()._sh_ap_notify()
