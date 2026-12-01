"""Boards show only the main tasks: sequence steps (tasks with a next task) are hidden by the default
filter "მხოლოდ მთავარი დავალებები"; the card lists its sub-tasks and steps on demand
(static/src/card_lists)."""
from odoo import api, fields, models
from odoo.fields import Domain

CLOSED = ('1_done', '1_canceled')
STATE_LABEL = {'1_done': '✔ დასრულდა', '1_canceled': 'გაუქმდა', '04_waiting_normal': '🔒 ელოდება'}
# stage of a step, shown next to its name in the card list
KIND_LABEL = {'new': '🆕 ახალი', 'accepted': '📥 მიღებული', 'in_progress': '▶ მიმდინარე',
              'on_hold': '⏸ შეჩერებული', 'review': '🔎 შემოწმებაზე', 'returned': '↩ დაბრუნებული'}


class ProjectTask(models.Model):
    _inherit = 'project.task'

    sh_is_step = fields.Boolean('თანმიმდევრობის ნაბიჯი', compute='_compute_sh_is_step', store=True, index=True,
                                help="დავალებას აქვს შემდეგი დავალება თანმიმდევრობაში.")
    sh_step_total = fields.Integer(compute='_compute_sh_step_counts')
    sh_step_done = fields.Integer(compute='_compute_sh_step_counts')

    @api.depends('dependent_ids')
    def _compute_sh_is_step(self):
        for task in self:
            task.sh_is_step = bool(task.dependent_ids)

    def _compute_sh_step_counts(self):
        for task in self:
            prev = task._sh_all_previous() if task.id else self.browse()
            task.sh_step_total = len(prev)
            task.sh_step_done = len(prev.filtered(lambda t: t.state in CLOSED))

    # ------------------------------------------------------------------ badge on a step card
    # wait - a previous step is still open; turn - the previous ones are closed, the step can be worked on
    sh_step_badge = fields.Selection([('wait', 'ელოდება წინა ნაბიჯს'), ('turn', 'შენი ჯერია')],
                                     compute='_compute_sh_step_badge')
    sh_step_pos = fields.Char(compute='_compute_sh_step_badge')
    sh_step_info = fields.Text(compute='_compute_sh_step_badge')

    def _compute_sh_step_badge(self):
        for task in self:
            task.sh_step_badge = task.sh_step_pos = task.sh_step_info = False
            if not task.id or not task.sh_is_step:
                continue
            me = task.sudo()
            # the main task: the end of the sequence
            main, seen = me, me.browse()
            while main.dependent_ids and main not in seen:
                seen |= main
                main = main.dependent_ids[:1]
            steps = main._sh_all_previous().filtered(lambda t: t.state != '1_canceled')
            level = self._sh_layers(steps | main)
            steps = steps.sorted(lambda t: (level.get(t.id, 0), t.sequence, t.id))
            num = {t.id: i + 1 for i, t in enumerate(steps)}
            if me.id not in num:
                continue
            task.sh_step_pos = '%d/%d' % (num[me.id], len(steps))

            def who(t):
                return ', '.join(t.user_ids.mapped('name')) or '-'

            open_prev = me._sh_drop_held(me._sh_all_previous().filtered(lambda t: t.state not in CLOSED))
            if task.state in CLOSED:
                continue
            lines = []
            if open_prev:
                task.sh_step_badge = 'wait'
                # only the steps it waits for directly - a long sequence does not fit on a card;
                # the earlier open ones are counted in one line
                direct = (open_prev & me.depend_on_ids) or open_prev.sorted(lambda t: num.get(t.id, 0))[-1:]
                for t in direct.sorted(lambda t: num.get(t.id, 0)):
                    lines.append('წინა: %s. %s - %s (%s)' % (num.get(t.id, '?'), t.name, who(t), t.stage_id.name or ''))
                if len(open_prev) > len(direct):
                    lines.append('მათ წინ კიდევ %d ღია ნაბიჯია' % (len(open_prev) - len(direct)))
                lines.append('მთავარი დავალება: „%s“%s' % (main.name, main.sh_number and ' (%s)' % main.sh_number or ''))
            else:
                task.sh_step_badge = 'turn'
                if me.depend_on_ids:
                    lines.append('წინა ნაბიჯი დასრულდა')
                for t in me.dependent_ids.filtered(lambda t: t.state != '1_canceled'):
                    if t == main:
                        lines.append('შემდეგი: მთავარი დავალება „%s“ - %s' % (t.name, who(t)))
                    else:
                        lines.append('შემდეგი: %s. %s - %s' % (num.get(t.id, '?'), t.name, who(t)))
            task.sh_step_info = chr(10).join(lines)

    # ------------------------------------------------------------------ the viewer's own step on the main task's card
    # The card of a main task is closed by default: without opening the list a person could not tell
    # that the turn of his step has come. returned - the reviewer sent a step of his back: it is to be
    # corrected and sent for confirmation again (red, comes first); turn - a step of his can be worked
    # on now; wait - his steps still wait for earlier ones. Nothing for a step that is with the reviewer.
    sh_my_step_state = fields.Selection([('returned', 'დასარედაქტირებელი'), ('turn', 'შესასრულებელი'),
                                         ('wait', 'მოლოდინში')], compute='_compute_sh_my_step')
    sh_my_step_text = fields.Char(compute='_compute_sh_my_step')

    @api.depends_context('uid')
    def _compute_sh_my_step(self):
        uid = self.env.uid
        for task in self:
            task.sh_my_step_state = task.sh_my_step_text = False
            if not task.id or task.sh_is_step or task.state in CLOSED:
                continue
            me = task.sudo()
            steps = me._sh_all_previous().filtered(lambda t: t.state != '1_canceled')
            if not steps:
                continue
            level = self._sh_layers(steps | me)
            steps = steps.sorted(lambda t: (level.get(t.id, 0), t.sequence, t.id))
            num = {t.id: i + 1 for i, t in enumerate(steps)}
            mine = steps.filtered(lambda t: t.state not in CLOSED and t.stage_id.sh_kind != 'review'
                                  and uid in (t.user_ids | t.sh_responsible_id).ids)
            if not mine:
                continue
            returned = mine.filtered(lambda t: t.stage_id.sh_kind == 'returned')
            ready = mine.filtered(lambda t: not t._sh_drop_held(
                t._sh_all_previous().filtered(lambda p: p.state not in CLOSED)))
            shown = returned or ready or mine
            text = '%d. %s' % (num[shown[0].id], shown[0].name)
            if len(shown) > 1:
                text += ' (+%d)' % (len(shown) - 1)
            task.sh_my_step_state = 'returned' if returned else 'turn' if ready else 'wait'
            task.sh_my_step_text = text

    # ------------------------------------------------------------------ steps off every board / list
    def _sh_hide_steps(self, domain):
        """Sequence steps are seen only inside their main task's card: every board, list and
        grouped view of tasks drops them - wherever it is opened from (an employee still sees the
        steps he performs, and a step that stands in another department than its main task is
        always shown). Kept when the domain
        asks for specific tasks (ids, e.g. "open these tasks" lists) or for steps explicitly,
        or with the context key sh_show_steps."""
        if self.env.context.get('sh_show_steps'):
            return domain
        text = str(domain or '')
        if "'sh_is_step'" in text or "'id'" in text or "'parent_id'" in text:
            return domain
        # a step of another department than its main task is a card of its own (task_department.py)
        hide = Domain('sh_is_step', '=', False) | Domain('sh_step_foreign', '=', True)
        # employees see their own steps as cards (with the step badge); project administrators don't
        if not self.env.user.has_group('project.group_project_manager'):
            hide = hide | Domain('user_ids', 'in', [self.env.uid])
        return Domain.AND([Domain(domain or []), hide])

    @api.model
    def web_search_read(self, domain, specification, offset=0, limit=None, order=None, count_limit=None):
        return super().web_search_read(self._sh_hide_steps(domain), specification, offset=offset, limit=limit,
                                       order=order, count_limit=count_limit)

    @api.model
    def web_read_group(self, domain, groupby, aggregates=(), limit=None, offset=0, order=None, **kwargs):
        return super().web_read_group(self._sh_hide_steps(domain), groupby, aggregates=aggregates, limit=limit,
                                      offset=offset, order=order, **kwargs)

    def sh_card_list(self, kind):
        """Items for the card: 'subtasks' or 'steps' (in order)."""
        self.ensure_one()
        me = self.sudo()
        if kind == 'steps':
            tasks = me._sh_all_previous()
            level = self._sh_layers(tasks | me)
            tasks = tasks.sorted(lambda t: (level.get(t.id, 0), t.sequence, t.id))
        else:
            tasks = me.child_ids.sorted(lambda t: (t.sequence, t.id))
        return [{
            'id': t.id,
            'name': t.name,
            'number': t.sh_number or '',
            'done': t.state in CLOSED,
            'label': self._sh_card_stage(t)[1],
            'kind': self._sh_card_stage(t)[0],
        } for t in tasks if t.state != '1_canceled']

    @staticmethod
    def _sh_card_stage(task):
        """(kind, label) of an item in the card list: where the step stands right now."""
        kind = task.stage_id.sh_kind
        if task.state == '1_done':
            return 'done', STATE_LABEL['1_done']
        if kind in ('on_hold', 'review', 'returned'):
            return kind, KIND_LABEL[kind]
        if task.state == '04_waiting_normal':
            return 'waiting', STATE_LABEL['04_waiting_normal']
        return kind or '', KIND_LABEL.get(kind, '')
