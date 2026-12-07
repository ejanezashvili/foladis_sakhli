"""Invite / add attendees by people (D-33): the standard window gets „ყველა თანამშრომელი“, „დეპარტამენტები“ (with
sub-departments) and „თანამშრომლები“. The chosen employees with a user are added (enrolled or invited, as the
button says) and the new ones get one notification by their own Odoo setting (inbox or e-mail) instead of the
standard e-mail (which needs the sender's e-mail and an outgoing mail server)."""
from odoo import _, api, fields, models
from odoo.exceptions import UserError


class SlideChannelInvite(models.TransientModel):
    _inherit = 'slide.channel.invite'

    sh_all_employees = fields.Boolean('ყველა თანამშრომელი')
    sh_department_ids = fields.Many2many('hr.department', string='დეპარტამენტები')
    sh_employee_ids = fields.Many2many('hr.employee', string='თანამშრომლები')
    sh_recipient_count = fields.Integer('დაემატება', compute='_compute_sh_recipient_count')

    def _sh_partners(self):
        self.ensure_one()
        employees = self.sh_employee_ids
        Employee = self.env['hr.employee']
        if self.sh_all_employees:
            employees |= Employee.search([])
        if self.sh_department_ids:
            employees |= Employee.search([('department_id', 'child_of', self.sh_department_ids.ids)])
        return employees.user_id.filtered(lambda u: not u.share).partner_id | self.partner_ids

    @api.depends('sh_all_employees', 'sh_department_ids', 'sh_employee_ids', 'partner_ids')
    def _compute_sh_recipient_count(self):
        for wizard in self:
            wizard.sh_recipient_count = len(wizard._sh_partners())

    def action_invite(self):
        self.ensure_one()
        partners = self._sh_partners()
        if not partners:
            raise UserError(_('აირჩიეთ თანამშრომლები, დეპარტამენტი ან „ყველა თანამშრომელი“.'))
        channel = self.channel_id
        reinvite = self.env['slide.channel.partner'].search([
            ('member_status', '=', 'invited'), ('channel_id', '=', channel.id), ('partner_id', 'in', partners.ids),
        ]) if not self.enroll_mode else self.env['slide.channel.partner']
        added = channel._action_add_members(
            partners - reinvite.partner_id, member_status='joined' if self.enroll_mode else 'invited',
            raise_on_access=True)
        if not self.enroll_mode:
            (reinvite | added).last_invitation_date = fields.Datetime.now()
        to_notify = (reinvite | added).partner_id
        if self.enroll_mode:
            text = 'თქვენ დაგემატათ კურსი „%s“.' % channel.name
        else:
            text = 'თქვენ მოგიწვიეს კურსზე „%s“ - გახსენით და დააჭირეთ რეგისტრაციას.' % channel.name
        channel._sh_notify_members(to_notify, 'კურსი: %s' % channel.name, text)
        return {'type': 'ir.actions.act_window_close'}
