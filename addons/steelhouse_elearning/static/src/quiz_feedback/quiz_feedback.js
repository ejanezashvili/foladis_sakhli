/* Quiz page: when the material hides the per-question result (sh_feedback_hidden), the answers stay neutral and one
   line says the quiz is not passed yet with the score (N of M wrong, % right; shown in every mode) (owner 2026-12-07; server side: controllers/main.py). */
import { Quiz } from "@website_slides/js/slides_course_quiz";

Quiz.include({
    /* Several-answers question (data-sh-multiple, views/website_slides_templates.xml): a click ticks / unticks the
       answer instead of replacing the choice; each answer has its own input name, so several stay ticked. */
    _onAnswerClick(ev) {
        const question = ev.currentTarget.closest(".o_wslides_js_lesson_quiz_question");
        if (question && question.dataset.shMultiple) {
            ev.preventDefault();
            if (!this.slide.completed) {
                const input = ev.currentTarget.querySelector("input[type=radio]");
                if (input && !input.disabled) {
                    input.checked = !input.checked;
                }
            }
            return;
        }
        return this._super(...arguments);
    },

    _renderAnswersHighlightingAndComments() {
        if (this.quiz && this.quiz.sh_feedback_hidden) {
            this.$("a.o_wslides_quiz_answer").each(function () {
                const $answer = $(this);
                $answer.removeClass("list-group-item-danger list-group-item-success");
                $answer.find("i.fa").addClass("d-none");
                $answer.find("i.fa-circle").removeClass("d-none");
            });
            return;
        }
        return this._super(...arguments);
    },

    _renderValidationInfo() {
        this._super(...arguments);
        const quiz = this.quiz || {};
        if (!quiz.sh_total || !quiz.sh_wrong || quiz.completed) {
            return;
        }
        const box = this.el.querySelector(".o_wslides_js_lesson_quiz_validation");
        if (box) {
            const right = Math.round((1000 * (quiz.sh_total - quiz.sh_wrong)) / quiz.sh_total) / 10;
            const note = document.createElement("div");
            note.className = "alert alert-warning mt-2 mb-0";
            note.textContent = `ტესტი ჯერ არ ჩაბარდა: ${quiz.sh_total}-დან ${quiz.sh_wrong} პასუხი არასწორია, სწორია ${right}%. ` +
                "გადაამოწმეთ და სცადეთ თავიდან.";
            box.appendChild(note);
        }
    },
});
