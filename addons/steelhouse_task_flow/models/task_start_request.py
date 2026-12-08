"""„დაწყების მოთხოვნა“: the performer of a task that waits for previous ones asks to start it, and the
main responsible decides in „დადასტურებები“ (D-39).

Who decides: the main responsible („მთავარი პასუხისმგებელი“) of the main task the step belongs to; for a
task that is not a step of a main task - the main responsible of its open previous tasks. Without one -
the reviewers of the same task(s), then their author. An administrator may always decide.
The request waits in „დადასტურებები“ (models/task_approvals.py) for that person only:
- „დაშვება“ - the task may start although the previous ones are still open: they no longer block it
  (start, review, done). The main task still waits for all its steps;
- „უარი“ (a reason is required) - it keeps waiting; the asker is told with the reason and may ask again.
A person who asks and is the deciding one gets the permission at once.
The request ends by itself when the previous tasks are finished.
"""
from datetime import timedelta

from markupsafe import Markup

from odoo import api, fields, models, _
from odoo.exceptions import UserError

from .task_returns import _local

CLOSED = ('1_done', '1_canceled')
# the same person cannot ask again sooner than this
AGAIN_AFTER = timedelta(hours=1)
HISTORY_LIMIT = 80


class ProjectTask(models.Model):
    _inherit = 'project.task'

    sh_start_request_date = fields.Datetime('დაწყება მოთხოვნილია', copy=False, readonly=True)
    sh_start_request_user_id = fields.Many2one('res.users', 'დაწყება მოითხოვა', copy=False, readonly=True)
    sh_start_request_state = fields.Selection(
        [('waiting', 'ელოდება გადაწყვეტილებას'), ('allowed', 'დაშვებულია'), ('refused', 'უარი')],
        string='დაწყების მოთხოვნა', copy=False, readonly=True, index=True, tracking=True)
    sh_start_decision_user_id = fields.Many2one('res.users', 'დაწყება გადაწყვიტა', copy=False, readonly=True,
                                                index=True)
    sh_start_decision_date = fields.Datetime('დაწყების გადაწყვეტილების დრო', copy=False, readonly=True)
    sh_start_refuse_reason = fields.Text('დაწყებაზე უარის მიზეზი', copy=False, readonly=True)
    sh_can_request_start = fields.Boolean(compute='_compute_sh_can_request_start')
    sh_can_decide_start = fields.Boolean(compute='_compute_sh_can_decide_start')
    sh_start_decider_names = fields.Char(compute='_compute_sh_can_decide_start')

    # ------------------------------------------------------------------ the sequence lock
    def _sh_start_allowed(self):
        self.ensure_one()
        return self.sh_start_request_state == 'allowed'

    @api.depends('sh_start_request_state')
    def _compute_state(self):
        super()._compute_state()
        for task in self.filtered(lambda t: t.state == '04_waiting_normal' and t._sh_start_allowed()):
            task.state = '01_in_progress'

    def is_blocked_by_dependences(self):
        if self._sh_start_allowed():
            return False
        return super().is_blocked_by_dependences()

    def _sh_open_previous(self):
        if self._sh_start_allowed():
            return self.sudo().browse()
        return super()._sh_open_previous()

    def _sh_open_before_review(self):
        prev, subs = super()._sh_open_before_review()
        if self._sh_start_allowed():
            prev = prev.browse()
        return prev, subs

    def _sh_drop_held(self, tasks):
        # the card texts („შენი ჯერია“ / „ელოდება“, task_card_lists.py) ask the same question
        if self._sh_start_allowed():
            return tasks.browse()
        return super()._sh_drop_held(tasks)

    def _sh_start_blockers(self):
        """The open previous tasks the request is about (also while the permission is not given)."""
        self.ensure_one()
        if self.is_template or self.state in CLOSED or self._sh_is_main():
            return self.sudo().browse()
        return super()._sh_open_previous()

    # ------------------------------------------------------------------ who decides
    def _sh_start_deciders(self):
        self.ensure_one()
        me = self.sudo()
        main = me.sh_main_task_id
        source = main if me.sh_is_step and main and main != me else me._sh_start_blockers()
        users = source.sh_responsible_id or source.reviewer_ids or source.create_uid
        return users.filtered(lambda u: u.active and not u.share)

    def _sh_may_decide_start(self):
        self.ensure_one()
        user = self.env.user
        return user.has_group('project.group_project_manager') or user in self._sh_start_deciders()

    @api.depends('state', 'user_ids', 'sh_responsible_id', 'depend_on_ids.state', 'sh_continue_ok',
                 'sh_start_request_state')
    @api.depends_context('uid')
    def _compute_sh_can_request_start(self):
        user = self.env.user
        for task in self:
            task.sh_can_request_start = bool(
                task.id and not task.is_template and task.state not in CLOSED
                and not task._sh_is_main()      # the main task waits for nobody: its steps are its own parts
                and user in (task.user_ids | task.sh_responsible_id)
                and task._sh_open_previous())

    @api.depends('sh_start_request_state', 'depend_on_ids.state', 'sh_main_task_id.sh_responsible_id')
    @api.depends_context('uid')
    def _compute_sh_can_decide_start(self):
        for task in self:
            waiting = bool(task.id and task.sh_start_request_state == 'waiting' and task._sh_start_blockers())
            task.sh_can_decide_start = waiting and task._sh_may_decide_start()
            task.sh_start_decider_names = ', '.join(task._sh_start_deciders().mapped('name')) if waiting else False

    # ------------------------------------------------------------------ asking
    def action_sh_request_start(self):
        """Asks the main responsible to let this task start before the previous ones are finished."""
        self.ensure_one()
        user = self.env.user
        if user not in (self.user_ids | self.sh_responsible_id):
            raise UserError(_("დაწყების მოთხოვნა შეუძლია ამ დავალების შემსრულებელს ან მთავარ პასუხისმგებელს."))
        prev = self.browse() if self._sh_is_main() else self._sh_open_previous()
        if not prev:
            raise UserError(_("დავალება აღარ ელოდება წინა დავალებებს - შეგიძლიათ დაიწყოთ."))
        now = fields.Datetime.now()
        if self.sh_start_request_state == 'waiting':
            raise UserError(_("მოთხოვნა უკვე გაგზავნილია და ელოდება გადაწყვეტილებას: %s",
                              ', '.join(self._sh_start_deciders().mapped('name')) or '-'))
        if self.sh_start_request_date and now - self.sh_start_request_date < AGAIN_AFTER:
            raise UserError(_("ხელახლა მოთხოვნა შეიძლება ერთი საათის შემდეგ."))
        me = self.sudo()
        deciders = self._sh_start_deciders()
        me.with_context(sh_flow_internal=True).write({
            'sh_start_request_date': now, 'sh_start_request_user_id': user.id, 'sh_start_request_state': 'waiting',
            'sh_start_decision_user_id': False, 'sh_start_decision_date': False, 'sh_start_refuse_reason': False})
        if user in deciders:
            # the asker is the deciding person: nobody else to wait for
            return self.sh_start_allow()
        me.with_context(mail_post_autofollow=False).message_post(
            body=Markup('🙋 <b>%s</b><br/>%s<br/><a href="/odoo/sh-approvals">%s</a>') % (
                _("%s ითხოვს დავალების დაწყებას წინა დავალების დასრულებამდე", user.name),
                _("ელოდება: %s", ', '.join(self._sh_label(t) for t in prev)),
                _("გადაწყვიტეთ „დადასტურებებში“")),
            partner_ids=deciders.partner_id.ids, author_id=user.partner_id.id,
            message_type='comment' if deciders else 'notification',
            subtype_xmlid='mail.mt_comment' if deciders else 'mail.mt_note')
        return True

    # ------------------------------------------------------------------ deciding
    def _sh_start_check_decide(self):
        self.ensure_one()
        if self.sh_start_request_state != 'waiting' or not self._sh_start_blockers():
            raise UserError(_("„%s“ აღარ ელოდება დაწყების გადაწყვეტილებას - სია განახლდება.", self.name))
        if not self._sh_may_decide_start():
            raise UserError(_("დაწყების მოთხოვნას წყვეტს მთავარი პასუხისმგებელი (%s) ან ადმინისტრატორი.",
                              ', '.join(self._sh_start_deciders().mapped('name')) or '-'))

    def _sh_start_decided(self, state, title, reason=False):
        user = self.env.user
        me = self.sudo()
        asker = me.sh_start_request_user_id
        me.with_context(sh_flow_internal=True).write({
            'sh_start_request_state': state, 'sh_start_decision_user_id': user.id,
            'sh_start_decision_date': fields.Datetime.now(), 'sh_start_refuse_reason': reason})
        users = (asker or me.user_ids).filtered(lambda u: u.active and not u.share) - user
        lines = [Markup('<b>%s</b>') % title]
        if reason:
            lines.append(_("მიზეზი: %s", reason))
        me.with_context(mail_post_autofollow=False).message_post(
            body=Markup('<br/>').join(lines), partner_ids=users.partner_id.ids, author_id=user.partner_id.id,
            message_type='comment' if users else 'notification',
            subtype_xmlid='mail.mt_comment' if users else 'mail.mt_note')
        return True

    def sh_start_allow(self):
        """„დაშვება“: the task may start although its previous tasks are still open."""
        self.ensure_one()
        self._sh_start_check_decide()
        return self._sh_start_decided(
            'allowed', _("▶ %s-მ დაუშვა: დავალება შეიძლება დაიწყოს წინა დავალების დასრულებამდე", self.env.user.name))

    def sh_start_refuse(self, reason):
        """„უარი“: the task keeps waiting for its previous tasks."""
        self.ensure_one()
        reason = (reason or '').strip()
        if not reason:
            raise UserError(_("მიუთითეთ უარის მიზეზი."))
        self._sh_start_check_decide()
        return self._sh_start_decided(
            'refused', _("✋ %s-მ უარი თქვა დაწყებაზე: დავალება ელოდება წინა დავალებებს", self.env.user.name), reason)

    def action_sh_open_approvals(self):
        return self.env['ir.actions.actions']._for_xml_id('steelhouse_task_flow.action_sh_task_approvals')

    # ------------------------------------------------------------------ data for „დადასტურებები“
    def _sh_start_item(self, now):
        self.ensure_one()
        me = self.sudo()
        asker = me.sh_start_request_user_id
        since = me.sh_start_request_date
        days = (_local(now).date() - _local(since).date()).days if since else 0
        return {
            'id': me.id,
            'number': me.sh_number or '',
            'name': me.name,
            'users': asker.name or ', '.join(me.user_ids.mapped('name')) or '-',
            'initials': ''.join(w[0] for w in (asker.name or '').split()[:2]),
            'color': asker.id % 6,
            'department': me.project_id.name or '',
            'project': me.sh_project_id.name or '',
            'main': self._sh_label(me.sh_main_task_id) if me.sh_is_step and me.sh_main_task_id != me else '',
            'waits_for': ', '.join('%s (%s)' % (self._sh_label(t), t.stage_id.name or '-')
                                   for t in me._sh_start_blockers()),
            'deciders': ', '.join(me._sh_start_deciders().mapped('name')) or '-',
            'since': _local(since).strftime('%d.%m.%Y %H:%M') if since else '',
            'days': days,
            'late': days >= 1,
        }

    @api.model
    def _sh_start_requests(self):
        """(mine to decide, asked by me) - requests that still wait."""
        user = self.env.user
        waiting = self.sudo().search([('sh_start_request_state', '=', 'waiting'), ('is_template', '=', False),
                                      ('state', 'not in', CLOSED)], order='sh_start_request_date')
        waiting = waiting.filtered(lambda t: t._sh_start_blockers())
        admin = user.has_group('project.group_project_manager')
        todo = waiting.filtered(lambda t: user in t._sh_start_deciders()
                                or admin and not t._sh_start_deciders())
        sent = (waiting - todo).filtered(lambda t: t.sh_start_request_user_id == user)
        return todo, sent

    @api.model
    def _sh_start_history(self):
        """My decisions about start requests, the newest first."""
        tasks = self.sudo().search(
            [('sh_start_decision_user_id', '=', self.env.uid), ('sh_start_request_state', 'in', ('allowed', 'refused')),
             ('is_template', '=', False)], order='sh_start_decision_date desc', limit=HISTORY_LIMIT)
        return [(t.sh_start_decision_date, {
            'id': t.id, 'kind': 'sok' if t.sh_start_request_state == 'allowed' else 'sno',
            'number': t.sh_number or '', 'name': t.name,
            'users': t.sh_start_request_user_id.name or '-', 'reason': (t.sh_start_refuse_reason or '').strip(),
        }) for t in tasks if t.sh_start_decision_date]

    @api.model
    def sh_approvals_data(self, tab='todo'):
        data = super().sh_approvals_data(tab=tab)
        now = fields.Datetime.now()
        todo, sent = self._sh_start_requests()
        data['counts']['todo'] += len(todo)
        data['counts']['sent'] += len(sent)
        data['starts'] = []
        if tab == 'sent':
            data['starts'] = [t._sh_start_item(now) for t in sent]
        elif tab == 'history':
            rows = [(fields.Datetime.to_datetime(_parse(h['date'])), h) for h in data['history']]
            rows += [(_local(when).replace(tzinfo=None), dict(row, date=_local(when).strftime('%d.%m.%Y %H:%M')))
                     for when, row in self._sh_start_history()]
            rows.sort(key=lambda r: r[0], reverse=True)
            data['history'] = [row for when, row in rows[:HISTORY_LIMIT]]
        else:
            data['starts'] = [t._sh_start_item(now) for t in todo]
        return data


def _parse(text):
    """'dd.mm.YYYY HH:MM' (the history rows of task_approvals.py) -> 'YYYY-mm-dd HH:MM:00'."""
    day, clock = text.split(' ')
    d, m, y = day.split('.')
    return '%s-%s-%s %s:00' % (y, m, d, clock)
