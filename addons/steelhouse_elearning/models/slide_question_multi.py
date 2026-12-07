"""Quiz question with several right answers (owner 2026-12-07): the administrator chooses per question whether the
employee picks one answer (standard) or several. A several-answers question counts as right only when exactly all
right answers are picked - not one more, not one less (controllers/main.py checks it, static/src/quiz_feedback lets
the employee tick several answers). A one-answer question must have exactly one right answer, so the choice stays
clear for the administrator. Standard checked: slide.question takes one answer per question (radio);
the survey „Certification“ supports multiple choice but is a separate survey app - not used (D-33)."""
from odoo import api, fields, models
from odoo.exceptions import ValidationError


class SlideQuestion(models.Model):
    _inherit = 'slide.question'

    sh_multiple_answers = fields.Boolean(
        'რამდენიმე პასუხის არჩევა',
        help='ჩართულია: თანამშრომელმა უნდა მონიშნოს ყველა სწორი პასუხი (კითხვა ჩაითვლება მხოლოდ ზუსტად ყველა სწორის '
             'მონიშვნისას). გამორთულია: ირჩევს ერთ პასუხს და კითხვას ერთი სწორი პასუხი აქვს.')

    @api.constrains('answer_ids', 'sh_multiple_answers')
    def _sh_check_one_right_answer(self):
        for question in self:
            if not question.sh_multiple_answers and len(question.answer_ids.filtered('is_correct')) > 1:
                raise ValidationError(
                    'კითხვას „%s“ რამდენიმე სწორი პასუხი აქვს მონიშნული. ჩართეთ „რამდენიმე პასუხის არჩევა“ '
                    'ან დატოვეთ ერთი სწორი პასუხი.' % question.question)
