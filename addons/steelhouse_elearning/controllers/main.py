"""Completion is set by the system only (owner 2026-12-07): opening a material marks it done in every course type
(standard does it for „Training“ courses only), a video when it ends, a material with a quiz only after the quiz;
the manual „done“ circle / „Mark Done“ / „Mark To Do“ are removed from the pages (views/website_slides_templates.xml).
Quiz feedback (models/slide_quiz_feedback.py): the per-question result is not sent while the material hides it.
Several-answers questions (models/slide_question_multi.py): right only when exactly all right answers are picked."""
from odoo import http
from odoo.addons.website_slides.controllers.main import WebsiteSlides


class WebsiteSlidesSh(WebsiteSlides):

    @http.route()
    def slide_view(self, slide, **kwargs):
        # a video is tracked to its end only in the fullscreen player - open videos there
        if (slide.active and slide.slide_category == 'video' and kwargs.get('fullscreen') != '1'
                and slide.channel_id.is_member):
            return http.request.redirect('%s?fullscreen=1' % slide.website_url)
        if (slide.active and not slide.is_category and slide.channel_id.channel_type == 'documentation'
                and slide.slide_category != 'video' and slide.can_self_mark_completed
                and not slide.user_has_completed):
            self._slide_mark_completed(slide)
        return super().slide_view(slide, **kwargs)

    def _get_slide_quiz_data(self, slide):
        values = super()._get_slide_quiz_data(slide)
        multiple = set(slide.sudo().question_ids.filtered('sh_multiple_answers').ids)
        for question in values.get('slide_questions') or []:
            question['sh_multiple_answers'] = question['id'] in multiple
        return values

    @http.route()
    def slide_quiz_submit(self, slide_id, answer_ids):
        """Several-answers questions: standard counts any picked right answer, so a question picked incompletely
        is sent to the standard check as one wrong answer of it (attempt counted, material not done) and its result
        is replaced by the exact check. Then quiz feedback by the material's setting: while hidden, every question
        comes back without right / wrong."""
        slide = http.request.env['slide.slide'].sudo().browse(int(slide_id)).exists()
        picked = http.request.env['slide.answer'].sudo().browse([int(a) for a in answer_ids or []]).exists()
        multi_result = {}
        for question in slide.question_ids.filtered('sh_multiple_answers'):
            chosen = picked.filtered(lambda a: a.question_id == question)
            if not chosen:
                continue  # standard answers „all questions must be answered“
            right = chosen == question.answer_ids.filtered('is_correct')
            multi_result[question.id] = right
            if not right:
                picked = (picked - chosen) | question.answer_ids.filtered(lambda a: not a.is_correct)[:1]
        result = super().slide_quiz_submit(slide_id, picked.ids if multi_result else answer_ids)
        if not isinstance(result, dict) or 'answers' not in result:
            return result
        for question_id, right in multi_result.items():
            result['answers'][question_id] = {'is_correct': right, 'comment': False}
        result['sh_total'] = len(result['answers'])
        result['sh_wrong'] = sum(1 for value in result['answers'].values() if not value.get('is_correct'))
        hidden = not result.get('completed') and slide._sh_quiz_feedback_hidden(result.get('quizAttemptsCount') or 0)
        if hidden:
            result['answers'] = {qid: {'is_correct': None, 'comment': False} for qid in result['answers']}
        result['sh_feedback_hidden'] = hidden
        return result
