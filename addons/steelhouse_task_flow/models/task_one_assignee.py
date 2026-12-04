"""A sub-task and a step of a sequence have one assignee („შემსრულებელი“) - D-25.

A sub-task (`parent_id`) or a sequence step (`sh_is_step`) is saved with at most one person in `user_ids`;
a second one gives an error on save; on the form a newly picked person replaces the old one. Main tasks keep several assignees. The rule is checked when the
assignees are written by a person; internal flows (`sh_flow_internal`: repeats, copies of a sequence) keep
what the source task had, so a task saved before the rule does not stop them.
"""
from odoo import _, api, models
from odoo.exceptions import ValidationError


class ProjectTask(models.Model):
    _inherit = 'project.task'

    @api.onchange('user_ids')
    def _onchange_sh_one_assignee(self):
        """On the form: a second person picked for a sub-task / step replaces the first one (with a notice),
        so two cannot be chosen. Removing people from a task saved before the rule is left to the person."""
        for task in self:
            if len(task.user_ids) <= 1 or not (task.parent_id or task.sh_is_step or task._origin.sh_is_step):
                continue
            added = task.user_ids - task._origin.user_ids
            if not added:
                continue
            task.user_ids = added[-1:]
            return {'warning': {
                'title': _("მხოლოდ ერთი შემსრულებელი"),
                'message': _("ქვედავალებას ერთი შემსრულებელი ჰყავს - დარჩა %s.", added[-1:].name),
            }}

    @api.constrains('user_ids', 'parent_id')
    def _check_sh_one_assignee(self):
        if self.env.context.get('sh_flow_internal'):
            return
        for task in self:
            if len(task.user_ids) > 1 and (task.parent_id or task.sh_is_step):
                raise ValidationError(_(
                    "„%(name)s“ - ქვედავალებას შეიძლება ჰყავდეს მხოლოდ ერთი შემსრულებელი "
                    "(ახლა: %(users)s). დატოვეთ ერთი.",
                    name=task.name, users=', '.join(task.user_ids.mapped('name'))))
