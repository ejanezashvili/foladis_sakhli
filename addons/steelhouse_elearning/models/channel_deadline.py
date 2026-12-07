"""Course deadline (D-33): a course may have a last date; N days before it (default 3) every member who has not
finished the course gets one reminder, by his own Odoo setting (inbox or e-mail). After the deadline nothing is
hidden. One reminder per deadline - moving the deadline sends a new one."""
from datetime import timedelta

from markupsafe import Markup, escape

from odoo import api, fields, models


class SlideChannel(models.Model):
    _inherit = 'slide.channel'

    sh_deadline = fields.Date('ბოლო ვადა', help='ამ თარიღამდე უნდა გაიარონ კურსი.')
    sh_reminder_days = fields.Integer('შეხსენება ვადამდე (დღე)', default=3,
                                      help='რამდენი დღით ადრე მიიღონ შეხსენება მათ, ვისაც კურსი არ დაუსრულებია.')
    sh_reminder_sent_for = fields.Date(copy=False, readonly=True)

    def _sh_notify_members(self, partners, subject, text):
        """One notification to the partners - Odoo routes it by each user's setting (inbox / e-mail)."""
        self.ensure_one()
        if not partners:
            return
        url = self.website_absolute_url or self.website_url
        text_html = Markup('<br/>').join(escape(line) for line in text.splitlines())
        body = Markup('<p>%s</p><p><a href="%s">%s</a></p>') % (text_html, url, escape(self.name))
        self.sudo().message_notify(
            partner_ids=partners.ids, subject=subject, body=body,
            email_layout_xmlid='mail.mail_notification_light')

    @api.model
    def _sh_cron_deadline_reminder(self):
        today = fields.Date.context_today(self)
        for channel in self.sudo().search([('sh_deadline', '>=', today)]):
            if channel.sh_reminder_sent_for == channel.sh_deadline:
                continue
            if today < channel.sh_deadline - timedelta(days=max(channel.sh_reminder_days, 0)):
                continue
            members = channel.channel_partner_all_ids.filtered(lambda m: m.active and m.member_status != 'completed')
            partners = members.partner_id.filtered(lambda p: p.user_ids.filtered(lambda u: not u.share))
            channel._sh_notify_members(
                partners, 'კურსის ვადა: %s' % channel.name,
                'შეხსენება: კურსი „%s“ უნდა დაასრულოთ %s-მდე.' % (
                    channel.name, channel.sh_deadline.strftime('%d.%m.%Y')))
            channel.sh_reminder_sent_for = channel.sh_deadline
