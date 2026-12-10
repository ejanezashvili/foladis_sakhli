"""Hold and resume (შეჩერება / განახლება):

- a task taken out of "შეჩერებული" (the button „განახლება“ or any working stage) goes back to the stage
  it had before the hold (owner 2026-12-10, D-44; before: always "ახალი"). A main task whose steps are not all
  done cannot be "მიღებული" / "მიმდინარე" - then "ახალი"; HR requests before approval stay in "ახალი";
- a whole concrete project can be put on hold (administrators / the project manager): all its open
  tasks go to "შეჩერებული"; resuming the project brings back to their earlier stage only the tasks the project
  hold stopped (a task held on its own stays held, a finished one stays finished);
- a single task on hold: only it stops. The next task(s) in its sequence get a notice and a
  permission button (optional, manual): the performer, main responsible or reviewer of the HELD
  task (or an administrator) may let the next one start without waiting. Nobody else can.
"""
import re

from markupsafe import Markup

from odoo import api, fields, models, _
from odoo.exceptions import UserError

CLOSED = ('1_done', '1_canceled')
# leaving "შეჩერებული" for one of these stages = resume -> the stage before the hold
RESUME_KINDS = ('new', 'accepted', 'in_progress', 'review', 'done')


class ProjectTask(models.Model):
    _inherit = 'project.task'

    # put on hold together with its project (resuming the project resumes only these)
    sh_held_by_project = fields.Boolean(copy=False, readonly=True)
    # the stage the task had when it was put on hold - a resume brings it back there
    sh_pre_hold_stage_id = fields.Many2one('project.task.type', copy=False, readonly=True)
    # resumed after a hold (the step card says „განახლებული“); a new hold clears it
    sh_resumed = fields.Boolean('განახლებული', copy=False, readonly=True)
    # the assignee chose to go on although a previous task is on hold
    sh_continue_ok = fields.Boolean('გაგრძელდა შეჩერებული წინა დავალების გარეშე', copy=False, readonly=True)
    sh_prev_held = fields.Boolean(compute='_compute_sh_prev_held')
    sh_prev_held_info = fields.Char(compute='_compute_sh_prev_held')
    # on the waiting task: I may give it the permission to start
    sh_can_continue = fields.Boolean(compute='_compute_sh_can_continue')
    # on the held task: its next task(s) wait for a permission I may give
    sh_can_allow_next = fields.Boolean(compute='_compute_sh_can_allow_next')
    sh_allow_next_info = fields.Char(compute='_compute_sh_can_allow_next')

    def _sh_is_held(self):
        self.ensure_one()
        return self.state not in CLOSED and self.stage_id.sh_kind == 'on_hold'

    @api.depends('depend_on_ids.stage_id', 'depend_on_ids.state')
    def _compute_sh_prev_held(self):
        for task in self:
            open_prev = task.sudo().depend_on_ids.filtered(lambda t: t.state not in CLOSED)
            held = open_prev.filtered(lambda t: t._sh_is_held())
            # only when the held task(s) are all that blocks it - otherwise "გაგრძელება" would change nothing
            task.sh_prev_held = bool(held) and held == open_prev
            task.sh_prev_held_info = ', '.join(
                '%s%s%s' % (t.sh_number and t.sh_number + ' ' or '', t.name,
                            t.hold_reason and ' („%s“)' % t.hold_reason.strip() or '') for t in held)

    # ------------------------------------------------------------------ the sequence lock
    def _sh_drop_held(self, tasks):
        """With "გაგრძელება" pressed, previous tasks on hold no longer block this one."""
        self.ensure_one()
        if not self.sh_continue_ok:
            return tasks
        return tasks.filtered(lambda t: not t._sh_is_held())

    @api.depends('sh_continue_ok', 'depend_on_ids.stage_id')
    def _compute_state(self):
        super()._compute_state()
        for task in self.filtered(lambda t: t.sh_continue_ok and t.state == '04_waiting_normal'):
            if not task._sh_drop_held(task.sudo().depend_on_ids.filtered(lambda t: t.state not in CLOSED)):
                task.state = '01_in_progress'

    def is_blocked_by_dependences(self):
        if self.sh_continue_ok:
            return bool(self._sh_drop_held(self.sudo().depend_on_ids.filtered(lambda t: t.state not in CLOSED)))
        return super().is_blocked_by_dependences()

    def _sh_open_previous(self):
        return self._sh_drop_held(super()._sh_open_previous())

    def _sh_open_before_review(self):
        prev, subs = super()._sh_open_before_review()
        return self._sh_drop_held(prev), subs

    # the permission is given by the people of the HELD task, never by the next one itself
    def _sh_may_allow_after(self):
        """The user may let the next task start: performer, main responsible or reviewer of the
        held task(s) in self, or an administrator."""
        user = self.env.user
        held = self.sudo()
        return (user.has_group('project.group_project_manager')
                or user in (held.user_ids | held.sh_responsible_id | held.reviewer_ids))

    def _sh_next_waiting_permission(self):
        """Next tasks that only wait for this held one and have no permission yet."""
        self.ensure_one()
        me = self.sudo()
        if not me._sh_is_held():
            return me.browse()
        return me.dependent_ids.filtered(
            lambda t: t.state not in CLOSED and not t.sh_continue_ok and t.sh_prev_held)

    @api.depends('depend_on_ids.stage_id', 'depend_on_ids.state', 'sh_continue_ok')
    @api.depends_context('uid')
    def _compute_sh_can_continue(self):
        for task in self:
            held = task.sudo().depend_on_ids.filtered(lambda t: t._sh_is_held())
            task.sh_can_continue = bool(task.sh_prev_held and not task.sh_continue_ok and held._sh_may_allow_after())

    @api.depends('stage_id', 'state', 'dependent_ids.sh_continue_ok', 'dependent_ids.state')
    @api.depends_context('uid')
    def _compute_sh_can_allow_next(self):
        for task in self:
            nxt = task._sh_next_waiting_permission()
            task.sh_can_allow_next = bool(nxt) and task._sh_may_allow_after()
            task.sh_allow_next_info = ', '.join(
                '%s%s' % (t.sh_number and t.sh_number + ' ' or '', t.name) for t in nxt)

    def action_sh_continue(self):
        """"▶ დაწყების ნებართვა" on the waiting task: it may start although the previous one is on hold."""
        self.ensure_one()
        user = self.env.user
        if not self.sh_prev_held:
            raise UserError(_("წინა დავალება აღარ არის შეჩერებული."))
        held_tasks = self.sudo().depend_on_ids.filtered(lambda t: t._sh_is_held())
        if not held_tasks._sh_may_allow_after():
            raise UserError(_("დაწყების ნებართვას იძლევა შეჩერებული წინა დავალების შემსრულებელი, "
                              "მთავარი პასუხისმგებელი, შემმოწმებელი ან ადმინისტრატორი."))
        held = self.sh_prev_held_info
        me = self.sudo()
        me.with_context(sh_flow_internal=True).write({'sh_continue_ok': True})
        users = (me.user_ids | me.sh_responsible_id).filtered(lambda u: u.active and not u.share) - user
        me.with_context(mail_post_autofollow=False).message_post(
            body=Markup('▶ <b>%s</b><br/>%s') % (
                _("%s-მ დართო ნება: დავალება შეიძლება დაიწყოს შეჩერებული წინა დავალების გარეშე", user.name), held),
            partner_ids=users.partner_id.ids, author_id=user.partner_id.id,
            message_type='comment' if users else 'notification',
            subtype_xmlid='mail.mt_comment' if users else 'mail.mt_note')
        return True

    def action_sh_allow_next(self):
        """"▶ შემდეგის დაშვება" on the held task: its next task(s) may start without waiting for it."""
        self.ensure_one()
        if not self._sh_may_allow_after():
            raise UserError(_("შემდეგი დავალების დაშვება შეუძლია ამ დავალების შემსრულებელს, "
                              "მთავარ პასუხისმგებელს, შემმოწმებელს ან ადმინისტრატორს."))
        nxt = self._sh_next_waiting_permission()
        if not nxt:
            raise UserError(_("შემდეგი დავალება არ ელოდება ნებართვას."))
        for task in nxt:
            task.action_sh_continue()
        self.sudo().message_post(
            body=Markup('▶ <b>%s</b><br/>%s') % (
                _("%s-მ დაუშვა შემდეგი დავალების დაწყება", self.env.user.name),
                ', '.join(nxt.mapped('display_name'))),
            author_id=self.env.user.partner_id.id, message_type='notification', subtype_xmlid='mail.mt_note')
        return True

    def sh_chain_toggle_done(self, task_id):
        """The switch on a step card does not skip "განახლება": a held step is resumed first."""
        task = self._sh_chain_member(task_id)
        if task._sh_is_held():
            raise UserError(_("„%s“ შეჩერებულია - ჯერ განაახლეთ (დაბრუნდება წინა სტადიაზე).", task.name))
        return super().sh_chain_toggle_done(task_id)

    # ------------------------------------------------------------------ hold: tell the next task
    def _sh_apply_reason(self, kind, reason, resume_date=False):
        res = super()._sh_apply_reason(kind, reason, resume_date=resume_date)
        if kind == 'on_hold' and not self.is_template and not self.env.context.get('sh_project_hold'):
            self._sh_notify_next_held(reason)
        return res

    def _sh_notify_next_held(self, reason):
        self.ensure_one()
        for nxt in self.sudo().dependent_ids.filtered(lambda t: t.state not in CLOSED and not t._sh_is_held()):
            if not nxt.sh_prev_held:  # still waits for other, not held, previous tasks
                continue
            users = (nxt.user_ids | nxt.sh_responsible_id).filtered(lambda u: u.active and not u.share)
            users -= self.env.user
            if not users:
                continue
            body = Markup('<b>%s</b><br/>%s<br/>%s') % (
                _("შენი წინა დავალება შეჩერდა: %s", self.display_name),
                _("მიზეზი: %s", reason or '-'),
                _("შენი დავალება „%s“ ელოდება. დაიწყება მხოლოდ მაშინ, თუ შეჩერებული დავალების "
                  "შემსრულებელი, მთავარი პასუხისმგებელი ან შემმოწმებელი დართავს ნებას.", nxt.name))
            nxt.with_context(mail_post_autofollow=False).message_post(
                body=body, partner_ids=users.partner_id.ids, author_id=self.env.user.partner_id.id,
                message_type='comment', subtype_xmlid='mail.mt_comment')

    # ------------------------------------------------------------------ resume: back to the stage before the hold
    def write(self, vals):
        if (not vals.get('stage_id') or self.env.context.get('sh_flow_internal')
                or self.env.context.get('sh_resume_new')):
            return super().write(vals)
        kind = self.env['project.task.type'].browse(vals['stage_id']).sh_kind
        if kind == 'on_hold':
            for task in self.filtered(lambda t: t.stage_id and t.stage_id.sh_kind != 'on_hold'):
                task.sudo().with_context(sh_flow_internal=True).write(
                    {'sh_pre_hold_stage_id': task.stage_id.id, 'sh_resumed': False})
        # cancelling / returning a held task keeps its own way; any working stage means "resume"
        # the button „განახლება“ may also go back to "დაბრუნებული" (the stage before the hold)
        is_resume = kind in RESUME_KINDS or self.env.context.get('sh_resume_button')
        resumed = self.filtered(lambda t: t.stage_id.sh_kind == 'on_hold') if is_resume else self.browse()
        if not resumed:
            return super().write(vals)
        res = True
        rest = self - resumed
        if rest:
            res = super(ProjectTask, rest).write(vals)
        # each resumed task goes back to the stage it had before the hold (see _sh_resume_stage)
        for task in resumed:
            new = task._sh_resume_stage()
            task_vals = dict(vals, stage_id=(new or task.env['project.task.type'].browse(vals['stage_id'])).id)
            task_vals.pop('state', None)
            super(ProjectTask, task.with_context(sh_resume_new=True)).write(task_vals)
            task.sudo().with_context(sh_flow_internal=True).write(
                {'sh_held_by_project': False, 'sh_pre_hold_stage_id': False, 'sh_resumed': True})
            task._sh_resumed_notify()
        return res

    def _sh_pre_hold_stage(self):
        """The stage before the hold: kept on the task, or (holds older than 19.0.1.223.0) read from the
        task history line „⏸ დავალება შეჩერდა · ეტაპი: <stage> → შეჩერებული“ (task_log.py)."""
        self.ensure_one()
        if self.sh_pre_hold_stage_id:
            return self.sh_pre_hold_stage_id
        msg = self.env['mail.message'].sudo().search([
            ('model', '=', 'project.task'), ('res_id', '=', self.id),
            ('body', 'ilike', 'დავალება შეჩერდა'), ('body', 'ilike', 'ეტაპი')], order='id desc', limit=1)
        text = re.sub(r'<[^>]+>', ' ', msg.body or '')
        found = re.search(r'ეტაპი:\s*(.+?)\s*→', text)
        if not found:
            return self.env['project.task.type']
        name = ' '.join(found.group(1).split())
        stages = self.project_id.type_ids.with_context(lang='ka_GE')
        return stages.filtered(lambda st: st.name == name and st.sh_kind != 'on_hold')[:1]

    def _sh_resume_kind(self):
        """Kind of the stage a resumed task goes back to: the one before the hold ("ახალი" when unknown).
        A main task whose steps are not all done cannot be "მიღებული" / "მიმდინარე" (task_step_wait.py);
        other modules may keep a task in "ახალი" too (HR before approval)."""
        self.ensure_one()
        prev = self._sh_pre_hold_stage()
        kind = prev.sh_kind if prev.sh_kind in RESUME_KINDS + ('returned',) else 'new'
        if kind in ('accepted', 'in_progress') and self._sh_step_wait_steps():
            kind = 'new'
        return kind

    def _sh_resume_stage(self):
        self.ensure_one()
        kind = self._sh_resume_kind()
        prev = self._sh_pre_hold_stage()
        if prev.sh_kind == kind and prev in self.project_id.type_ids:
            return prev
        return self._sh_stage_of_kind(kind) or self._sh_stage_of_kind('new')

    def action_sh_resume(self):
        """Button „განახლება“ on a held task: back to the stage before the hold (see write)."""
        for task in self.filtered(lambda t: t._sh_is_held()):
            stage = task._sh_resume_stage()
            if not stage:
                raise UserError(_("დეპარტამენტს „ახალი“ სტადია არ აქვს."))
            task.with_context(sh_resume_button=True).write({'stage_id': stage.id})
        return True

    def _sh_resumed_notify(self):
        self.ensure_one()
        users = self.user_ids.filtered(lambda u: u.active and not u.share) - self.env.user
        where = self.stage_id.name or ''
        body = Markup('▶ <b>%s</b>') % _("დავალება განახლდა - გადავიდა „%s“-ში (განაახლა: %s)", where, self.env.user.name)
        self.sudo().with_context(mail_post_autofollow=False).message_post(
            body=body, partner_ids=users.partner_id.ids, author_id=self.env.user.partner_id.id,
            message_type='comment' if users else 'notification',
            subtype_xmlid='mail.mt_comment' if users else 'mail.mt_note')


class ProjectProject(models.Model):
    _inherit = 'project.project'

    sh_on_hold = fields.Boolean('შეჩერებულია', copy=False, readonly=True, tracking=True)
    sh_hold_reason = fields.Text('შეჩერების მიზეზი', copy=False, readonly=True)
    sh_hold_date = fields.Date('შეჩერების თარიღი', copy=False, readonly=True)
    sh_resume_date = fields.Date('განახლების თარიღი', copy=False, readonly=True)
    sh_can_hold = fields.Boolean(compute='_compute_sh_can_hold')

    @api.depends_context('uid')
    @api.depends('user_id')
    def _compute_sh_can_hold(self):
        admin = self.env.user.has_group('project.group_project_manager')
        for project in self:
            project.sh_can_hold = not project.sh_is_department and (admin or project.user_id == self.env.user)

    def _sh_check_can_hold(self):
        for project in self:
            if project.sh_is_department:
                raise UserError(_("დეპარტამენტს მთლიანად ვერ შეაჩერებთ - მხოლოდ კონკრეტულ პროექტს."))
            if not project.sh_can_hold:
                raise UserError(_("პროექტის შეჩერება / განახლება შეუძლია ადმინისტრატორს ან პროექტის მენეჯერს."))

    def action_sh_project_hold(self):
        self.ensure_one()
        self._sh_check_can_hold()
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'steelhouse.project.hold.wizard',
            'view_mode': 'form',
            'target': 'new',
            'name': _("პროექტის შეჩერება"),
            'context': {'default_project_id': self.id},
        }

    def _sh_hold(self, reason, resume_date):
        self.ensure_one()
        self._sh_check_can_hold()
        tasks = self.env['project.task'].sudo().search([
            ('sh_project_id', '=', self.id), ('state', 'not in', CLOSED), ('is_template', '=', False)])
        tasks = tasks.filtered(lambda t: t.stage_id.sh_kind != 'on_hold')
        for task in tasks:
            if not task._sh_stage_of_kind('on_hold'):
                continue
            task.with_context(sh_project_hold=True)._sh_apply_reason(
                'on_hold', _("პროექტი შეჩერდა: %s", reason), resume_date)
            task.with_context(sh_flow_internal=True).write({'sh_held_by_project': True})
        self.sudo().write({'sh_on_hold': True, 'sh_hold_reason': reason, 'sh_resume_date': resume_date,
                           'sh_hold_date': fields.Date.context_today(self)})
        self.message_post(body=Markup('⏸ <b>%s</b><br/>%s') % (
            _("პროექტი შეჩერდა (%s დავალება)", len(tasks)), _("მიზეზი: %s", reason)))
        return True

    def action_sh_project_resume(self):
        self.ensure_one()
        self._sh_check_can_hold()
        tasks = self.env['project.task'].sudo().search([
            ('sh_project_id', '=', self.id), ('sh_held_by_project', '=', True), ('state', 'not in', CLOSED)])
        tasks = tasks.filtered(lambda t: t.stage_id.sh_kind == 'on_hold')
        for task in tasks:
            new = task._sh_resume_stage()
            if new:
                task.write({'stage_id': new.id})
        self.env['project.task'].sudo().search([('sh_project_id', '=', self.id), ('sh_held_by_project', '=', True)]) \
            .with_context(sh_flow_internal=True).write({'sh_held_by_project': False})
        self.sudo().write({'sh_on_hold': False, 'sh_resume_date': fields.Date.context_today(self)})
        self.message_post(body=Markup('▶ <b>%s</b>') % _("პროექტი განახლდა - %s დავალება დაბრუნდა წინა სტადიაზე", len(tasks)))
        return True


class ProjectHoldWizard(models.TransientModel):
    _name = 'steelhouse.project.hold.wizard'
    _description = 'პროექტის შეჩერება'

    project_id = fields.Many2one('project.project', required=True, ondelete='cascade')
    reason = fields.Text('შეჩერების მიზეზი', required=True)
    resume_date = fields.Date('განახლების თარიღი')

    def action_confirm(self):
        self.ensure_one()
        if not (self.reason or '').strip():
            raise UserError(_("მიუთითეთ მიზეზი."))
        self.project_id._sh_hold(self.reason.strip(), self.resume_date)
        return {'type': 'ir.actions.act_window_close'}
