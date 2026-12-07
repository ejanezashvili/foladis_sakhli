"""Quiz answers feedback (owner 2026-12-07): showing which answers were right / wrong after every try lets an employee
pass by trying the options one by one. The administrator chooses per material: show after every try (standard),
never show, or show only after N tries. Hidden feedback = the employee only learns that the quiz is not passed yet
(controllers/main.py strips the per-question result, static/src/quiz_feedback patches the quiz page)."""
from odoo import fields, models


class SlideSlide(models.Model):
    _inherit = 'slide.slide'

    sh_quiz_feedback = fields.Selection([
        ('always', 'ყოველი ცდის შემდეგ'),
        ('after', 'მითითებული ცდების შემდეგ'),
        ('never', 'არასდროს'),
    ], string='სწორი / არასწორი პასუხების ჩვენება', default='always', required=True,
        help='ტესტის გაგზავნის შემდეგ ხედავს თუ არა თანამშრომელი, რომელ კითხვას უპასუხა სწორად და რომელს - არასწორად.')
    sh_quiz_feedback_after = fields.Integer('რამდენი ცდის შემდეგ', default=3)

    def _sh_quiz_feedback_hidden(self, attempts):
        self.ensure_one()
        if self.sh_quiz_feedback == 'never':
            return True
        if self.sh_quiz_feedback == 'after':
            return attempts < max(self.sh_quiz_feedback_after, 1)
        return False
