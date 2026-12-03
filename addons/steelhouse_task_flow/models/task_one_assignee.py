"""A sub-task and a step of a sequence have one assignee („შემსრულებელი“) - D-25.

A sub-task (`parent_id`) or a sequence step (`sh_is_step`) is saved with at most one person in `user_ids`;
a second one gives an error on save. Main tasks keep several assignees. The rule is checked when the
assignees are written by a person; internal flows (`sh_flow_internal`: repeats, copies of a sequence) keep
what the source task had, so a task saved before the rule does not stop them.
"""
from odoo import _, api, models
from odoo.exceptions import ValidationError


class ProjectTask(models.Model):
    _inherit = 'project.task'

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
