"""„ტესტის ატვირთვა“ - a quiz from a Word file (owner 2026-12-08, D-37): HR writes the test in Word and uploads it on the
content's „ქვიზი“ tab; the questions and answers are created on the content. Standard checked: eLearning has no quiz
import (questions are typed one by one); Odoo's „Import“ (Excel / CSV) needs Odoo's column format - the owner chose Word.

File rule: a question is a paragraph, its answers are the lines under it, an empty line between questions; a number at
the start („1.“, „1)“) is optional and also starts a new question; a right answer starts with „*“; two or more „*“ make
a several-answers question (sh_multiple_answers). The .docx is read as a zip with XML (no new library); Word's automatic
numbering, pictures and tables are ignored. Nothing is saved when a question breaks the rule - the message lists them."""
import base64
import io
import re
import zipfile
from xml.etree import ElementTree

from odoo import fields, models
from odoo.exceptions import UserError

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
NUMBER_RE = re.compile(r'^\s*\d{1,3}\s*[.)]\s*')
BULLET_RE = re.compile(r'^\s*[-–•·]\s+')


def sh_docx_paragraphs(data):
    """Text of the body paragraphs of a .docx (tables and text boxes skipped), in order."""
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as docx:
            xml = docx.read('word/document.xml')
    except (zipfile.BadZipFile, KeyError):
        raise UserError('ფაილი Word-ის .docx არ არის. ძველი .doc ან PDF ფაილი Word-ში გახსენით და შეინახეთ '
                        '„Word Document (.docx)“-ად, მერე ისევ ატვირთეთ.')
    body = ElementTree.fromstring(xml).find(W + 'body')
    lines = []
    for paragraph in body.findall(W + 'p') if body is not None else []:
        parts = []
        for node in paragraph.iter():
            if node.tag == W + 't':
                parts.append(node.text or '')
            elif node.tag == W + 'tab':
                parts.append(' ')
            elif node.tag in (W + 'br', W + 'cr'):
                parts.append('\n')
        for line in ''.join(parts).split('\n'):
            lines.append(line.replace('\xa0', ' ').strip())
    return lines


def sh_parse_quiz(lines):
    """[(question, [(answer, is_correct), ...]), ...] and the list of errors (by question number)."""
    blocks, current = [], None
    for line in lines:
        if not line:
            current = None
            continue
        starts_question = bool(NUMBER_RE.match(line)) and not line.lstrip().startswith('*')
        if current is None or starts_question:
            current = {'question': NUMBER_RE.sub('', line, count=1).strip(), 'answers': []}
            blocks.append(current)
            continue
        text = BULLET_RE.sub('', line, count=1)
        correct = text.startswith('*')
        text = text.lstrip('*').strip()
        if text:
            current['answers'].append((text, correct))
    errors = []
    for number, block in enumerate(blocks, 1):
        name = '%d. „%s“' % (number, block['question'][:60])
        answers = block['answers']
        if not block['question']:
            errors.append('%d. კითხვის ტექსტი ცარიელია' % number)
        elif len(answers) < 2:
            errors.append('%s - საჭიროა მინიმუმ 2 პასუხი (კითხვის ქვეშ, ცარიელი სტრიქონის გარეშე)' % name)
        elif not any(correct for _text, correct in answers):
            errors.append('%s - არცერთ პასუხს არ აქვს „*“ (სწორი პასუხი)' % name)
        elif all(correct for _text, correct in answers):
            errors.append('%s - ყველა პასუხს აქვს „*“; ერთი არასწორი პასუხი მაინც საჭიროა' % name)
    return [(b['question'], b['answers']) for b in blocks], errors


class SteelhouseQuizImport(models.TransientModel):
    _name = 'steelhouse.quiz.import'
    _description = 'ტესტის ატვირთვა Word-ის ფაილიდან'

    slide_id = fields.Many2one('slide.slide', string='მასალა', required=True, readonly=True)
    file = fields.Binary('Word-ის ფაილი (.docx)', required=True)
    filename = fields.Char('ფაილის სახელი')
    mode = fields.Selection([('add', 'დაემატოს არსებულ კითხვებს'), ('replace', 'ჩაანაცვლოს არსებული კითხვები')],
                            string='არსებული კითხვები', required=True, default='add')
    question_count = fields.Integer(related='slide_id.questions_count', string='ახლა კითხვები')

    def action_import(self):
        self.ensure_one()
        if self.filename and not self.filename.lower().endswith('.docx'):
            raise UserError('აირჩიეთ Word-ის .docx ფაილი (ახლა: %s). ძველი .doc ან PDF Word-ში გახსენით და შეინახეთ '
                            '„Word Document (.docx)“-ად.' % self.filename)
        questions, errors = sh_parse_quiz(sh_docx_paragraphs(base64.b64decode(self.file)))
        if not questions:
            raise UserError('ფაილში კითხვები ვერ მოიძებნა. ნიმუში ნახეთ ფანჯარაში - „ნიმუშის ჩამოტვირთვა“.')
        if errors:
            raise UserError('ტესტი არ ჩაიტვირთა - გაასწორეთ ფაილი და ატვირთეთ ისევ:\n\n' + '\n'.join(errors))
        slide = self.slide_id
        if self.mode == 'replace':
            slide.question_ids.unlink()
        start = max(slide.question_ids.mapped('sequence') or [0])
        self.env['slide.question'].create([{
            'slide_id': slide.id,
            'sequence': start + number,
            'question': question,
            'sh_multiple_answers': sum(1 for _t, correct in answers if correct) > 1,
            'answer_ids': [(0, 0, {'sequence': index, 'text_value': text, 'is_correct': correct})
                           for index, (text, correct) in enumerate(answers, 1)],
        } for number, (question, answers) in enumerate(questions, 1)])
        message = 'ჩაიტვირთა %d კითხვა.' % len(questions)
        if hasattr(self.env.user, '_bus_send'):
            self.env.user._bus_send('simple_notification', {'type': 'success', 'message': message})
        # closing the window reloads the content form, so the new questions are seen at once
        return {'type': 'ir.actions.act_window_close'}

class SlideSlide(models.Model):
    _inherit = 'slide.slide'

    def action_sh_quiz_import(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'ტესტის ატვირთვა',
            'res_model': 'steelhouse.quiz.import',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_slide_id': self.id},
        }
