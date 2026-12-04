"""The people of the steps are assignees of the main task (D-27).

- Whoever is the assignee of a step of a sequence becomes an assignee („შემსრულებელი“) of the sequence's
  main task, at once, without the reason dialog. The other assignees of the main task are put on by hand,
  as before; a new step does not take the main task's assignees (unchanged).
- A person put on this way is written in `steelhouse.task.step.assignee`. When he is no longer on any open
  step (the step's assignee changed, the step was cancelled / deleted / taken out of the sequence) he is
  taken off the main task again - only if he came from a step: someone already on the main task is kept.
- A person of an open step cannot be taken off the main task by hand: the form shows the warning
  „შემსრულებელი თანმიმდევრობაშია“ with his steps (static/src/task_handover), the server refuses it too.
- Every change is logged in the report „პასუხისმგებლის და შემსრულებლის ცვლილებები“ with the reason
  „ნაბიჯიდან ავტომატურად“.
- Only open main tasks (not done / cancelled, not templates). Existing ones were filled once on upgrade
  (source „backfill“, migrations/19.0.1.201.0).
- Undo for chosen tasks: `_sh_step_assignees_revert()` (script `deploy/revert_step_assignees.py`) takes off
  the people the rule put on and switches the rule off for those tasks (`sh_step_auto_off`).
"""
from odoo import _, api, fields, models
from odoo.exceptions import UserError

CLOSED = ('1_done', '1_canceled')
REASON = "ნაბიჯიდან ავტომატურად"
WATCH = ('user_ids', 'depend_on_ids', 'dependent_ids', 'state', 'active')


class TaskStepAssignee(models.Model):
    _name = 'steelhouse.task.step.assignee'
    _description = 'ნაბიჯიდან დამატებული შემსრულებელი'
    _order = 'id'

    task_id = fields.Many2one('project.task', string='მთავარი დავალება', required=True, ondelete='cascade', index=True)
    user_id = fields.Many2one('res.users', string='შემსრულებელი', required=True, ondelete='cascade', index=True)
    source = fields.Selection([('auto', 'ავტომატურად'), ('backfill', 'ერთჯერადი შევსება')],
                              string='წყარო', required=True, default='auto')
    date = fields.Datetime('როდის', required=True, default=fields.Datetime.now)


class ProjectTask(models.Model):
    _inherit = 'project.task'

    sh_step_auto_off = fields.Boolean(
        'ნაბიჯების შემსრულებლები ხელით', copy=False,
        help="ჩართულია: ნაბიჯების შემსრულებლები მთავარ დავალებაზე ავტომატურად აღარ ემატება.")
    sh_step_user_ids = fields.Many2many('res.users', compute='_compute_sh_step_user_ids',
                                        string='ნაბიჯიდან დამატებულები')

    def _compute_sh_step_user_ids(self):
        Log = self.env['steelhouse.task.step.assignee'].sudo()
        for task in self:
            task.sh_step_user_ids = Log.search([('task_id', '=', task._origin.id)]).user_id if task._origin.id else False

    # ------------------------------------------------------------------ the rule
    def _sh_step_sync(self, source='auto'):
        """Bring the assignees of these main tasks in line with the people of their open steps."""
        Log = self.env['steelhouse.task.step.assignee'].sudo()
        for main in self.sudo().exists():
            if main.is_template or not main.project_id or main.sh_step_auto_off or main.sh_is_step:
                continue
            if main.state in CLOSED:
                continue
            _steps, wanted = main._sh_step_people()
            logs = Log.search([('task_id', '=', main.id)])
            add = wanted - main.user_ids
            gone = logs.filtered(lambda l: l.user_id not in wanted)
            off = gone.user_id & main.user_ids
            gone.unlink()
            if not add and not off:
                continue
            cmds = [(4, u.id) for u in add] + [(3, u.id) for u in off]
            main.with_context(sh_step_sync=True, sh_flow_internal=True, sh_handover_reason=REASON).write(
                {'user_ids': cmds})
            for user in add:
                Log.create({'task_id': main.id, 'user_id': user.id, 'source': source})

    def _sh_step_people(self):
        """Open steps of this main task, and their people."""
        self.ensure_one()
        steps = self._sh_all_previous().filtered(lambda t: t.state != '1_canceled' and t.active)
        return steps, steps.user_ids.filtered(lambda u: u.active and not u.share)

    def sh_step_steps_of_user(self, user_id):
        """For the warning on the form: the open steps of this main task that `user_id` does."""
        self.ensure_one()
        self.check_access('read')
        steps, _people = self._sh_step_people()
        return [{'number': s.sh_number or '', 'name': s.name, 'stage': s.stage_id.name or ''}
                for s in steps.filtered(lambda t: user_id in t.user_ids.ids)]

    def _sh_step_mains(self):
        """Main tasks of the sequences these tasks are in."""
        mains = self.browse()
        for task in self.sudo().exists():
            if task.sh_is_step or task.depend_on_ids:
                mains |= task._sh_chain_main()
        return mains

    def write(self, vals):
        if self.env.context.get('sh_step_sync') or not any(f in vals for f in WATCH):
            return super().write(vals)
        if 'user_ids' in vals and not self.env.context.get('sh_flow_internal'):
            self._sh_step_keep_people(vals)
        before = self._sh_step_mains() if ('depend_on_ids' in vals or 'dependent_ids' in vals) else self.browse()
        res = super().write(vals)
        (before | self._sh_step_mains())._sh_step_sync()
        return res

    def _sh_step_keep_people(self, vals):
        """A person of an open step cannot be taken off the main task (the form shows a warning first)."""
        for main in self.sudo():
            if main.sh_step_auto_off or main.sh_is_step or main.is_template or main.state in CLOSED \
                    or not main.depend_on_ids:
                continue
            _steps, people = main._sh_step_people()
            after = self._sh_users_after(main.user_ids, vals['user_ids'])
            kept_off = (main.user_ids - after) & people
            if kept_off:
                raise UserError(_(
                    "%(users)s თანმიმდევრობაში ნაბიჯის შემსრულებელია - მთავარი დავალებიდან ვერ მოიხსნება. "
                    "ჯერ „თანმიმდევრობაში“ ნაბიჯზე შეცვალეთ შემსრულებელი ან მოხსენით ნაბიჯი.",
                    users=', '.join(kept_off.mapped('name'))))

    @staticmethod
    def _sh_users_after(users, commands):
        """The users a many2many write would leave (commands 3, 4, 5, 6 and plain ids)."""
        ids = set(users.ids)
        for cmd in commands:
            if isinstance(cmd, int):
                ids.add(cmd)
            elif cmd[0] == 3:
                ids.discard(cmd[1])
            elif cmd[0] == 4:
                ids.add(cmd[1])
            elif cmd[0] == 5:
                ids = set()
            elif cmd[0] == 6:
                ids = set(cmd[2])
        return users.browse(list(ids))

    @api.model_create_multi
    def create(self, vals_list):
        tasks = super().create(vals_list)
        if not self.env.context.get('sh_step_sync'):
            tasks.filtered('depend_on_ids')._sh_step_mains()._sh_step_sync()
        return tasks

    def unlink(self):
        mains = self.browse() if self.env.context.get('sh_step_sync') else self._sh_step_mains() - self
        res = super().unlink()
        mains._sh_step_sync()
        return res

    # ------------------------------------------------------------------ undo
    def _sh_step_assignees_revert(self):
        """Take off the people this rule put on, and switch the rule off for these tasks.
        Returns {task number: [names taken off]}."""
        Log = self.env['steelhouse.task.step.assignee'].sudo()
        done = {}
        for main in self.sudo():
            logs = Log.search([('task_id', '=', main.id)])
            off = logs.user_id & main.user_ids
            main.with_context(sh_step_sync=True, sh_flow_internal=True).write({'sh_step_auto_off': True})
            if off:
                main.with_context(sh_step_sync=True, sh_flow_internal=True,
                                  sh_handover_reason=_("ნაბიჯიდან დამატებულების დაბრუნება")).write(
                    {'user_ids': [(3, u.id) for u in off]})
            logs.unlink()
            done[main.sh_number or str(main.id)] = off.mapped('name')
        return done

    # ------------------------------------------------------------------ repeating tasks
    def _sh_repeat_once(self, on_date):
        """The new occurrence keeps the marks: who came from a step, and whether the rule is off."""
        new = super()._sh_repeat_once(on_date)
        Log = self.env['steelhouse.task.step.assignee'].sudo()
        have = Log.search([('task_id', '=', new.id)]).user_id
        for log in Log.search([('task_id', '=', self.id)]):
            if log.user_id in new.user_ids and log.user_id not in have:
                Log.create({'task_id': new.id, 'user_id': log.user_id.id, 'source': log.source})
        if self.sh_step_auto_off:
            new.with_context(sh_step_sync=True, sh_flow_internal=True).write({'sh_step_auto_off': True})
        return new
