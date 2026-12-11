"""„ჩემი დავალებები“: a held task stands in the personal column „შეჩერებული“ (owner 2026-12-11, D-45).

- every user has the personal column „შეჩერებული“ (a personal stage with `sh_personal_hold`, after „მოგვიანებით“);
  new users get it with the other default personal columns;
- a task put on hold moves there for each of its assignees (the column it was in is kept on the personal row);
  when it leaves „შეჩერებული“ (resume, cancel, a project resume ...) it goes back to that column;
- the column follows the hold only: a card cannot be dragged into it or out of it by hand - the hold / resume
  buttons do that.
"""
from odoo import api, fields, models, _
from odoo.exceptions import UserError

HOLD_NAME = 'შეჩერებული'
PERSONAL_KEYS = ('personal_stage_type_id', 'personal_stage_type_ids', 'personal_stage_id')


class ProjectTaskType(models.Model):
    _inherit = 'project.task.type'

    # the personal column „შეჩერებული“ of its user
    sh_personal_hold = fields.Boolean(copy=False, readonly=True)


class ProjectTaskStagePersonal(models.Model):
    _inherit = 'project.task.stage.personal'

    # the personal column the task was in when it was put on hold
    sh_pre_hold_stage_id = fields.Many2one('project.task.type', ondelete='set null')


class ProjectTask(models.Model):
    _inherit = 'project.task'

    @api.model
    def _get_default_personal_stage_create_vals(self, user_id):
        vals = super()._get_default_personal_stage_create_vals(user_id)
        # same sequence as „მოგვიანებით“, created after it: stands right after it
        vals.append({'sequence': 5, 'name': HOLD_NAME, 'user_id': user_id, 'fold': False, 'sh_personal_hold': True})
        return vals

    @api.model
    def _sh_personal_hold_stage(self, user):
        """The user's personal column „შეჩერებული“; made if the user has personal columns but not this one."""
        Stage = self.env['project.task.type'].sudo()
        stage = Stage.search([('user_id', '=', user.id), ('sh_personal_hold', '=', True)], limit=1)
        if not stage and Stage.search_count([('user_id', '=', user.id)], limit=1):
            stage = Stage.with_context(lang=user.lang or self.env.lang, default_project_ids=False).create(
                {'sequence': 5, 'name': HOLD_NAME, 'user_id': user.id, 'fold': False, 'sh_personal_hold': True})
        return stage

    def _sh_personal_to_hold(self):
        if not self:
            return
        self.sudo()._populate_missing_personal_stages()
        rows = self.env['project.task.stage.personal'].sudo().search([('task_id', 'in', self.ids)])
        for row in rows:
            if row.stage_id.sh_personal_hold or not row.user_id.active or row.user_id.share:
                continue
            hold = self._sh_personal_hold_stage(row.user_id)
            if hold:
                row.write({'sh_pre_hold_stage_id': row.stage_id.id, 'stage_id': hold.id})

    def _sh_personal_from_hold(self):
        if not self:
            return
        Stage = self.env['project.task.type'].sudo()
        rows = self.env['project.task.stage.personal'].sudo().search(
            [('task_id', 'in', self.ids), ('stage_id.sh_personal_hold', '=', True)])
        for row in rows:
            back = row.sh_pre_hold_stage_id
            if not back or back.user_id != row.user_id or back.sh_personal_hold:
                back = Stage.search([('user_id', '=', row.user_id.id), ('sh_personal_hold', '=', False)], limit=1)
            row.write({'stage_id': back.id or False, 'sh_pre_hold_stage_id': False})

    def write(self, vals):
        watch = 'stage_id' in vals or 'user_ids' in vals
        held_before = {t.id for t in self if t.stage_id.sh_kind == 'on_hold'} if watch else set()
        res = super().write(vals)
        if watch:
            held = self.filtered(lambda t: t.stage_id.sh_kind == 'on_hold')
            # just held, or held with a new assignee: into „შეჩერებული“ (rows already there are skipped)
            held._sh_personal_to_hold()
            self.filtered(lambda t: t.id in held_before and t not in held)._sh_personal_from_hold()
        if any(k in vals for k in PERSONAL_KEYS) and not self.env.su:
            rows = self.env['project.task.stage.personal'].sudo().search(
                [('task_id', 'in', self.ids), ('user_id', '=', self.env.uid)])
            for row in rows:
                is_held = row.task_id.stage_id.sh_kind == 'on_hold'
                if row.stage_id.sh_personal_hold and not is_held:
                    raise UserError(_("„შეჩერებული“ სვეტში დავალება თავისით გადადის, როცა მას შეაჩერებენ."))
                if is_held and not row.stage_id.sh_personal_hold:
                    raise UserError(_("შეჩერებული დავალება აქედან თავისით გადადის, როცა მას განაახლებენ (ღილაკი „▶ განახლება“)."))
        return res
