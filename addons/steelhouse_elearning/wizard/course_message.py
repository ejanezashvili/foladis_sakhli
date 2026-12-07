"""„Contact Attendees“ = a plain message to the course members (D-33, owner 2026-12-07: the e-mail marketing builder
is too much - HR only writes what it wants and sends it as a reminder). The standard button
(mass_mailing_slides.action_mass_mailing_attendees) opens this window instead of the mailing form; the text goes to
the members as an Odoo notification by each user's own setting (inbox or e-mail)."""
from odoo import _, api, fields, models
from odoo.exceptions import UserError


class SteelhouseCourseMessage(models.TransientModel):
    _name = 'steelhouse.course.message'
    _description = 'შეტყობინება კურსის მონაწილეებს'

    channel_id = fields.Many2one('slide.channel', string='კურსი', required=True, readonly=True)
    sh_only_unfinished = fields.Boolean('მხოლოდ მათ, ვისაც კურსი არ დაუსრულებია')
    body = fields.Text('ტექსტი', required=True)
    recipient_count = fields.Integer('მიიღებს', compute='_compute_recipient_count')

    def _sh_partners(self):
        self.ensure_one()
        members = self.channel_id.sudo().channel_partner_all_ids.filtered('active')
        if self.sh_only_unfinished:
            members = members.filtered(lambda m: m.member_status != 'completed')
        return members.partner_id.filtered(lambda p: p.user_ids.filtered(lambda u: not u.share))

    @api.depends('channel_id', 'sh_only_unfinished')
    def _compute_recipient_count(self):
        for wizard in self:
            wizard.recipient_count = len(wizard._sh_partners()) if wizard.channel_id else 0

    def action_send(self):
        self.ensure_one()
        partners = self._sh_partners()
        if not partners:
            raise UserError(_('კურსს მიმღები არ ჰყავს.'))
        self.channel_id._sh_notify_members(partners, 'კურსი: %s' % self.channel_id.name, self.body.strip())
        return {'type': 'ir.actions.act_window_close'}


class SlideChannel(models.Model):
    _inherit = 'slide.channel'

    def action_mass_mailing_attendees(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'შეტყობინება მონაწილეებს',
            'res_model': 'steelhouse.course.message',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_channel_id': self.id},
        }
