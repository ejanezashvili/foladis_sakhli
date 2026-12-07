"""The main task of a sequence is accepted only after all its steps are finished (D-31).

Before: the main task never waited (task_chain_main.py) - it could be accepted at any time; only „შემოწმებაზე“ /
„დასრულებული“ waited for the steps. With the people of the steps as its assignees (D-27), the person of a
locked step saw „მიღება“ on the main task and started it.
Rule: while a step of the sequence is open (not done and confirmed by its reviewer, not cancelled), the main
task cannot be accepted - the button „მიღება“ is hidden (`sh_step_wait`) and moving it to „მიღებული“ /
„მიმდინარე“ is refused, for everyone. The steps themselves keep their own rule: a step starts when the tasks
before it are finished or its start is allowed with „▶ შემდეგის დაშვება“ (task_hold.py).
Main tasks accepted before the rule stay where they are.
"""
from odoo import _, api, fields, models
from odoo.exceptions import UserError

CLOSED = ('1_done', '1_canceled')


class ProjectTask(models.Model):
    _inherit = 'project.task'

    sh_step_wait = fields.Boolean('ნაბიჯები დაუსრულებელია', compute='_compute_sh_step_wait')

    def _sh_step_wait_steps(self):
        """The open steps that keep this main task from being accepted (empty = not limited)."""
        self.ensure_one()
        if not self.id or self.is_template or not self._sh_is_main():
            return self.browse()
        return self._sh_all_previous().filtered(lambda t: t.active and t.state not in CLOSED)

    @api.depends('depend_on_ids', 'depend_on_ids.state')
    def _compute_sh_step_wait(self):
        for task in self:
            task.sh_step_wait = bool(task._origin._sh_step_wait_steps()) if task._origin.id else False

    def _sh_check_not_waiting(self, kind):
        if kind in ('accepted', 'in_progress'):
            for task in self.filtered(lambda t: not t.is_template):
                steps = task._sh_step_wait_steps()
                if steps:
                    raise UserError(_(
                        "„%(task)s“ ჯერ ვერ მიიღება - მთავარი დავალება მიიღება მხოლოდ მას შემდეგ, რაც ყველა "
                        "ნაბიჯი შესრულდება და შემოწმდება. დაუსრულებელი ნაბიჯები:\n%(steps)s",
                        task=task.name,
                        steps='\n'.join('• %s%s (%s)' % (s.sh_number and s.sh_number + ' ' or '', s.name,
                                                        s.stage_id.name or '-') for s in steps)))
        return super()._sh_check_not_waiting(kind)
