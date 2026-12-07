"""Course cover (owner's visuals 2026-12-07, Milestone 5): a course without an uploaded image is shown with a coloured
gradient and an icon - on the website cards, the course page and the backend kanban. The colour is the standard
course colour (`color`, picked on the backend kanban card or in the course form); the icon is chosen by HR.
An uploaded image is always shown as is."""
from odoo import fields, models

SH_COVER_ICONS = [
    ('cap', 'სასწავლო ქუდი'),
    ('users', 'ადამიანები'),
    ('user', 'ადამიანი'),
    ('question', 'კითხვა'),
    ('document', 'დოკუმენტი'),
    ('book', 'წიგნი'),
    ('video', 'ვიდეო'),
    ('shield', 'უსაფრთხოება'),
    ('cogs', 'ტექნიკა'),
    ('star', 'ვარსკვლავი'),
]
SH_COVER_FA = {
    'cap': 'fa-graduation-cap', 'users': 'fa-users', 'user': 'fa-user-o', 'question': 'fa-question-circle-o',
    'document': 'fa-file-text-o', 'book': 'fa-book', 'video': 'fa-play-circle-o', 'shield': 'fa-shield',
    'cogs': 'fa-cogs', 'star': 'fa-star-o',
}


class SlideChannel(models.Model):
    _inherit = 'slide.channel'

    sh_cover_icon = fields.Selection(SH_COVER_ICONS, string='ყდის ხატულა', default='cap', required=True,
                                     help='ჩანს კურსის ყდაზე, როცა კურსს სურათი არ აქვს (ფერი - კურსის ფერი).')

    def _sh_cover_classes(self):
        """CSS classes of the cover when there is no image: gradient by colour index + font-awesome icon."""
        self.ensure_one()
        return 'o_sh_cover_c%d' % ((self.color or 0) % 12), SH_COVER_FA.get(self.sh_cover_icon, 'fa-graduation-cap')


class SlideSlide(models.Model):
    _inherit = 'slide.slide'

    # content kanban tile in the course colour (backend look, views/backend_theme_views.xml)
    sh_channel_color = fields.Integer(related='channel_id.color', string='კურსის ფერი')
