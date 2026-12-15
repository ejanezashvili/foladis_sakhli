<!-- last-synced: 2026-12-15, commit: 836607c -->
# Technical spec — ფოლადის სახლი (Odoo 19.0 Community)

Modules: `steelhouse_task_flow` 19.0.1.178.0 (installed), `steelhouse_hr` 19.0.1.68.0 (installed), `steelhouse_hr_tasks` 19.0.1.27.0 (installed), `steelhouse_project` 19.0.1.0.1 (not installed).
Version-by-version detail: `README.md`. The field and view tables below are generated from the sources (commit in line 1).

## Data model

### Module `steelhouse_task_flow`


**`hr.department`** - MODIFIED - `models/hr_department.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_all_manager_user_ids` | Many2many |  | compute `_compute_sh_all_manager_user_ids` | -> `res.users`, stored |


**`project.project`** - MODIFIED - `models/project_project.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_is_department` | Boolean |  |  |  |
| `sh_department_id` | Many2one |  |  | -> `hr.department` |
| `sh_task_ids` | One2many |  |  | -> `project.task` |
| `sh_overdue_count` | Integer |  | compute `_compute_sh_overdue_count` |  |


**`project.task`** - MODIFIED - `models/project_task.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `partner_id` | Many2one |  |  |  |
| `sh_project_id` | Many2one |  |  | -> `project.project`, tracked |
| `sh_department_id` | Many2one |  | related `project_id.sh_department_id` | stored |
| `sh_kind` | Selection |  | related `stage_id.sh_kind` | stored |
| `reviewer_ids` | Many2many |  |  | -> `res.users`, tracked; empty on create -> the creator; editable on the form by the creator and by those who may edit the task (D-24, 196) |
| `reviewer_id` | Many2one |  | compute `_compute_reviewer_id` | -> `res.users`, stored |
| `evidence_required` | Boolean |  |  | tracked |
| `hold_reason` | Text |  |  | tracked, not copied |
| `hold_date` | Date |  |  | tracked, not copied |
| `sh_hold_info` | Char |  | compute `_compute_sh_hold_info` |  |
| `resume_date` | Date |  |  | tracked, not copied |
| `return_reason` | Text |  |  | tracked, not copied |
| `cancel_reason` | Text |  |  | tracked, not copied |
| `priority` | Selection |  |  |  |
| `sh_responsible_id` | Many2one |  |  | -> `res.users`, tracked |
| `sh_work_start` | Date |  |  | tracked |
| `sh_category` | Selection |  |  | tracked |
| `sh_branch` | Selection |  |  | tracked |
| `sh_manual_progress` | Integer |  |  |  |
| `sh_progress` | Integer |  | compute `_compute_sh_progress` | stored |


**`project.task.type`** - MODIFIED - `models/project_task_type.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_kind` | Selection |  |  |  |

- `project.task` - MODIFIED - `models/task_approvals.py`: no fields (methods only)

**`project.task`** - MODIFIED - `models/task_card.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_comment_count` | Integer |  | compute `_compute_sh_comment_count` |  |
| `sh_deadline_str` | Char |  | compute `_compute_sh_deadline_str` |  |


**`project.task`** - MODIFIED - `models/task_card_lists.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_is_step` | Boolean |  | compute `_compute_sh_is_step` | stored |
| `sh_step_total` | Integer |  | compute `_compute_sh_step_counts` |  |
| `sh_step_done` | Integer |  | compute `_compute_sh_step_counts` |  |
| `sh_step_badge` | Selection |  | compute `_compute_sh_step_badge` |  |
| `sh_step_pos` | Char |  | compute `_compute_sh_step_badge` |  |
| `sh_step_info` | Text |  | compute `_compute_sh_step_badge` | since 188: only the steps it waits for directly + one line with the number of earlier open ones |
| `sh_my_step_state` | Selection |  | compute `_compute_sh_my_step`, per viewer (`depends_context('uid')`) | on a main task: `returned` / `turn` / `wait` for the viewer's own step (D-21) |
| `sh_my_step_text` | Char |  | compute `_compute_sh_my_step` | "N. step name" (+ "(+k)" when several) |


**`project.task`** - MODIFIED - `models/task_card_step.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_step_main_label` | Char |  | compute `_compute_sh_step_chain` |  |
| `sh_step_chain_total` | Integer |  | compute `_compute_sh_step_chain` |  |
| `sh_step_chain_done` | Integer |  | compute `_compute_sh_step_chain` |  |


**`project.task`** - MODIFIED - `models/task_chain.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_chain` | Char |  | compute `_compute_sh_chain` |  |
| `sh_parallel_ids` | Many2many |  |  | -> `project.task`, not copied |
| `sh_waiting_for` | Char |  | compute `_compute_sh_waiting_for` |  |

- `project.task` - MODIFIED - `models/task_chain_check.py`: no fields (methods only)
- `project.task` - MODIFIED - `models/task_chain_main.py`: no fields (methods only)

**`project.task`** - MODIFIED - `models/task_chat.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_channel_id` | Many2one |  |  | -> `discuss.channel`, not copied |

- `project.task` - MODIFIED - `models/task_company_week.py`: no fields (methods only)
- `project.task` - MODIFIED - `models/task_dashboard.py`: no fields (methods only)
- `project.task` - MODIFIED - `models/task_edit_lock.py`: no fields (methods only)

**`project.task`** - MODIFIED - `models/task_final.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_final_note` | Text |  |  | tracked, not copied |
| `sh_final_attachment_ids` | Many2many |  |  | -> `ir.attachment`, not copied |
| `sh_done_user_id` | Many2one |  |  | -> `res.users`, not copied |
| `sh_done_date` | Datetime |  |  | not copied |
| `sh_is_admin` | Boolean |  | compute `_compute_sh_is_admin` |  |


**`steelhouse.task.final.wizard`** - NEW (wizard) - `models/task_final.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `task_id` | Many2one | yes |  | -> `project.task` |
| `note` | Text |  |  |  |
| `attachment_ids` | Many2many |  |  | -> `ir.attachment` |


**`project.task`** - MODIFIED - `models/task_hold.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_held_by_project` | Boolean |  |  | not copied |
| `sh_continue_ok` | Boolean |  |  | not copied |
| `sh_prev_held` | Boolean |  | compute `_compute_sh_prev_held` |  |
| `sh_prev_held_info` | Char |  | compute `_compute_sh_prev_held` |  |
| `sh_can_continue` | Boolean |  | compute `_compute_sh_can_continue` |  |
| `sh_can_allow_next` | Boolean |  | compute `_compute_sh_can_allow_next` |  |
| `sh_allow_next_info` | Char |  | compute `_compute_sh_can_allow_next` |  |
| `sh_pre_hold_stage_id` | Many2one `project.task.type` |  |  | stage before the hold; read-only, not copied (D-44) |
| `sh_resumed` | Boolean |  |  | „▶ განახლებული“ on the step card after a resume, until held again or closed; not copied (224, D-44) |

**`project.task`** - MODIFIED - `models/task_hold_history.py` (D-44)

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_hold_count` | Integer |  | compute `_compute_sh_hold_history` | holds of the task |
| `sh_hold_history` | Html |  | compute `_compute_sh_hold_history` | hold / resume list on the form |
| `sh_resume_info` | Char |  | compute `_compute_sh_hold_history` |  |

**`project.task.type`** - MODIFIED - `models/task_personal_hold.py` (D-45)

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_personal_hold` | Boolean |  |  | the personal column „შეჩერებული“ of a user; read-only, not copied |

**`project.task.stage.personal`** - MODIFIED - `models/task_personal_hold.py` (D-45)

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_pre_hold_stage_id` | Many2one `project.task.type` |  |  | personal column before the hold; ondelete set null |

- `project.project` - MODIFIED - `models/project_department_page.py`: no fields; `_search` / `_sh_is_dept_page` limit the page „დეპარტამენტები“ to the user's own departments (D-43)


**`project.project`** - MODIFIED - `models/task_hold.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_on_hold` | Boolean |  |  | tracked, not copied |
| `sh_hold_reason` | Text |  |  | not copied |
| `sh_hold_date` | Date |  |  | not copied |
| `sh_resume_date` | Date |  |  | not copied |
| `sh_can_hold` | Boolean |  | compute `_compute_sh_can_hold` |  |


**`steelhouse.project.hold.wizard`** - NEW (wizard) - `models/task_hold.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `project_id` | Many2one | yes |  | -> `project.project` |
| `reason` | Text | yes |  |  |
| `resume_date` | Date |  |  |  |

- `project.task` - MODIFIED - `models/task_log.py`: no fields (methods only)
- `ir.attachment` - MODIFIED - `models/task_log.py`: no fields (methods only)

**`res.users`** - MODIFIED - `models/task_notify.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `notification_type` | Selection |  |  |  |


**`project.task`** - MODIFIED - `models/task_notify.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_escalated` | Boolean |  |  | not copied |


**`project.project`** - MODIFIED - `models/task_number.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_code` | Char |  |  |  |
| `sh_number_next` | Integer |  |  | not copied |


**`project.task`** - MODIFIED - `models/task_number.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_number` | Char |  |  | not copied |


**`project.task`** - MODIFIED - `models/task_overdue.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_is_overdue` | Boolean |  | compute `_compute_sh_is_overdue` |  |
| `sh_overdue_notified` | Boolean |  |  | not copied |

- `project.task` - MODIFIED - `models/task_pdf.py`: no fields (methods only)
- `report.steelhouse_task_flow.report_sh_table` - NEW (abstract) - `models/task_pdf.py`: no fields (methods only)
- `project.task` - MODIFIED - `models/task_personal.py`: no fields (methods only)

**`project.task`** - MODIFIED - `models/task_phase.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_phase` | Selection |  | compute `_compute_sh_phase` | stored; value `hold` „შეჩერებული“ after „მუშავდება“ since 227 (D-45) |


**`project.task`** - MODIFIED - `models/task_repeat.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_repeat` | Boolean |  |  | tracked, not copied |
| `sh_repeat_interval` | Integer |  |  | not copied |
| `sh_repeat_unit` | Selection |  |  | not copied |
| `sh_repeat_start` | Date |  |  | tracked, not copied; label „დაწყება“ since 194 (was „ციკლის დაწყება“) |
| `sh_repeat_next` | Date |  |  | not copied |
| `sh_repeat_until_type` | Selection |  |  | not copied |
| `sh_repeat_until` | Date |  |  | not copied |
| `sh_create_date_str` | Char |  | compute `_compute_sh_create_date_str` |  |
| `sh_create_datetime_str` | Char |  | compute `_compute_sh_create_date_str` |  |
| `sh_repeat_origin_id` | Many2one |  |  | -> `project.task`, not copied |

- `project.task` - MODIFIED - `models/task_reports.py`: no fields (methods only)

**`sh.task.flow.event`** - NEW - `models/task_returns.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `task_id` | Many2one | yes |  | -> `project.task` |
| `kind` | Selection | yes |  |  |
| `date` | Datetime | yes |  |  |
| `user_id` | Many2one |  |  | -> `res.users` |
| `reason` | Text |  |  |  |


**`project.task`** - MODIFIED - `models/task_returns.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_return_count` | Integer |  | compute `_compute_sh_returns` |  |
| `sh_return_note` | Char |  | compute `_compute_sh_returns` |  |


**`project.task`** - MODIFIED - `models/task_stagebar.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_can_close` | Boolean |  | compute `_compute_sh_can_close` |  |


**`project.task`** - MODIFIED - `models/task_start_request.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_start_request_date` | Datetime |  |  | not copied |
| `sh_start_request_user_id` | Many2one `res.users` |  |  | who asked; not copied (209) |
| `sh_start_request_state` | Selection `waiting` / `allowed` / `refused` |  |  | indexed, tracked, not copied; `allowed` opens the sequence lock (209, D-39) |
| `sh_start_decision_user_id` | Many2one `res.users` |  |  | who decided; indexed, not copied (209) |
| `sh_start_decision_date` | Datetime |  |  | not copied (209) |
| `sh_start_refuse_reason` | Text |  |  | not copied (209) |
| `sh_can_request_start` | Boolean |  | compute `_compute_sh_can_request_start` |  |
| `sh_can_decide_start` | Boolean |  | compute `_compute_sh_can_decide_start` | the request waits and the user is the deciding person / an administrator |
| `sh_start_decider_names` | Char |  | compute `_compute_sh_can_decide_start` | shown to the asker on the form |

**2026-12-09 (209, D-39):** `models/task_start_request.py` overrides `_compute_state`, `is_blocked_by_dependences`, `_sh_open_previous`, `_sh_open_before_review`, `_sh_drop_held` (a task with `sh_start_request_state = 'allowed'` is not blocked by its open previous tasks) and extends `sh_approvals_data` (key `starts`, counts, history rows of kind `sok` / `sno`). New methods: `_sh_start_deciders`, `sh_start_allow`, `sh_start_refuse(reason)`, `action_sh_open_approvals`.


**`steelhouse.task.section`** - NEW - `models/task_steps.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `task_id` | Many2one | yes |  | -> `project.task` |
| `name` | Char |  |  |  |
| `sequence` | Integer |  |  |  |
| `user_id` | Many2one |  |  | -> `res.users` |
| `date_deadline` | Date |  |  |  |
| `done_date` | Datetime |  |  |  |
| `subtask_ids` | One2many |  |  | -> `project.task` |


**`project.task`** - MODIFIED - `models/task_steps.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_section_id` | Many2one |  |  | -> `steelhouse.task.section`, not copied |
| `sh_section_ids` | One2many |  |  | -> `steelhouse.task.section` |
| `sh_steps` | Char |  | compute `_compute_sh_steps` |  |


**`project.task`** - MODIFIED - `models/task_template.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_template_count` | Integer |  | compute `_compute_sh_template_count` |  |


**`steelhouse.task.template.wizard`** - NEW (wizard) - `models/task_template.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `task_id` | Many2one | yes |  | -> `project.task` |
| `name` | Char | yes |  |  |

- `project.task` - MODIFIED - `models/task_timeline.py`: no fields (methods only)

**`project.task`** - MODIFIED - `models/task_view_departments.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_department_project_ids` | Many2many |  |  | -> `project.project`, tracked |
| `sh_view_department_ids` | Many2many |  | compute `_compute_sh_view_department_ids` | -> `hr.department`, stored |
| `sh_is_mine` | Boolean |  | compute `_compute_sh_is_mine` |  |


**`res.users`** - MODIFIED - `models/task_visibility.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_see_all_tasks` | Boolean |  |  |  |
| `sh_see_subordinates` | Boolean |  |  |  |
| `sh_see_department_ids` | Many2many |  |  | -> `hr.department` |
| `sh_see_user_ids` | Many2many |  |  | -> `res.users` |
| `sh_see_user_all_ids` | Many2many |  | compute `_compute_sh_see_all_ids` | -> `res.users` |
| `sh_see_department_all_ids` | Many2many |  | compute `_compute_sh_see_all_ids` | -> `hr.department` |

- `hr.employee` - MODIFIED - `models/task_visibility.py`: no fields (methods only)
- `hr.department` - MODIFIED - `models/task_visibility.py`: no fields (methods only)

**`project.task`** - MODIFIED - `models/task_visibility.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_party_user_ids` | Many2many |  |  | -> `res.users`, not copied |
| `sh_extra_viewer_ids` | Many2many |  |  | -> `res.users`, tracked |
| `sh_job_viewer_ids` | Many2many |  |  | -> `res.users`, not copied |


**`project.task`** - MODIFIED - `models/task_worktime.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_wt_first` | Datetime |  |  | not copied |
| `sh_wt_run_from` | Datetime |  |  | not copied |
| `sh_wt_secs` | Float |  |  | not copied |
| `sh_wt_end` | Datetime |  |  | not copied |
| `sh_work_time` | Char |  | compute `_compute_sh_work_time` |  |
| `sh_work_time_note` | Char |  | compute `_compute_sh_work_time` |  |
| `sh_work_running` | Boolean |  | compute `_compute_sh_work_time` |  |


**`steelhouse.task.flow.wizard`** - NEW (wizard) - `wizard/task_flow_wizard.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `task_id` | Many2one | yes |  | -> `project.task` |
| `mode` | Selection | yes |  |  |
| `reason` | Text | yes |  |  |
| `resume_date` | Date |  |  |  |
| `hold_date` | Date |  |  |  |


**`steelhouse.task.responsible.change`** - NEW - `models/task_handover.py` (log of changes of the main responsible / assignees, D-17)

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `task_id` | Many2one | yes |  | -> `project.task`, cascade |
| `project_id` | Many2one |  | related `task_id.project_id`, stored | department |
| `date` | Datetime | yes |  | default now |
| `user_id` | Many2one |  |  | -> `res.users`, who made the change |
| `old_user_id` | Many2one |  |  | -> `res.users` (assignee taken off) |
| `new_user_id` | Many2one |  |  | -> `res.users` (assignee put on) |
| `reason` | Text |  |  | from the dialog; empty when changed by code |
| `kind` | Selection | yes |  | `responsible` / `assignee` |


**`project.task`** - MODIFIED - `models/task_handover.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_can_handover` | Boolean |  | compute `_compute_sh_can_handover` | asked of the saved task (`_origin`) - must not change while the field is edited |
| `sh_handover_reason` | Char |  |  | not stored; carries the reason from the dialog to `web_save` |


**`project.task`** - MODIFIED - `models/task_department.py` (D-18)

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_main_task_id` | Many2one |  | compute `_compute_sh_main_task_id`, stored, recursive | -> `project.task`, the main task of the sequence (the task itself when it is not a step) |
| `sh_step_foreign` | Boolean |  | compute `_compute_sh_step_foreign`, stored | a step on another department board than its main task |


- `project.task` - MODIFIED - `models/task_chat_progress.py`: no fields (OdooBot progress message in the shared chat)
- `project.task` - MODIFIED - `models/task_one_assignee.py` (D-25, 197-199): no fields; constraint `_check_sh_one_assignee` (a sub-task / step is saved with at most one assignee, skipped for `sh_flow_internal`), onchange `_onchange_sh_one_assignee` (a second person picked replaces the first)

**`steelhouse.task.step.assignee`** - NEW - `models/task_step_assignees.py` (who was put on a main task from a step, D-27)

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `task_id` | Many2one | yes |  | -> `project.task` (the main task), cascade |
| `user_id` | Many2one | yes |  | -> `res.users`, cascade |
| `source` | Selection |  |  | `auto` / `backfill` (filled once on upgrade 201) |
| `date` | Datetime | yes |  | default now |


**`project.task`** - MODIFIED - `models/task_step_assignees.py` (D-27, 201)

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_step_auto_off` | Boolean |  |  | the rule is switched off for this main task (set by the undo `_sh_step_assignees_revert`) |
| `sh_step_user_ids` | Many2many |  | compute `_compute_sh_step_user_ids` | -> `res.users`, the people of the open steps (green „⛓“ tags of `sh_assignees`) |


**2026-12-07 (202 - 205):** `project.task.sh_step_wait` (Boolean, compute - a step of the sequence is open, the main task cannot be accepted, `models/task_step_wait.py`, D-31); `project.project.name_create` with context `sh_task_project` creates / reuses a concrete project, `create` refuses a department board or a template to non-administrators (`models/project_project.py`, D-30); step sheet hides the main task's fields (`views/project_task_views.xml`, D-32).

**2026-12-08 (207 - 208):** no new fields. `models/task_chain_check.py`: `sh_chain_data` adds the node flag `check_locked` (the viewer may mark the step, but a previous step is still open). `models/task_self_review.py` (D-36): `_sh_is_own_reviewer`, `_sh_self_confirm`; extends `write` (a task entering `review`), `sh_chain_toggle_done` and `_sh_ap_notify`.

### Module `steelhouse_hr`


**`mail.activity.type`** - MODIFIED - `models/activity_type.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_system_only` | Boolean |  |  |  |


**`mail.activity`** - MODIFIED - `models/activity_type.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `activity_type_id` | Many2one |  |  |  |


**`mail.activity.schedule`** - MODIFIED (wizard) - `models/activity_type.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `activity_type_id` | Many2one |  |  |  |

- `mail.activity` - MODIFIED - `models/activity_type.py`: no fields (methods only)
- `res.users` - MODIFIED - `models/activity_type.py`: no fields (methods only)

**`hr.employee`** - MODIFIED - `models/employee_absence.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_absence_info` | Char |  | compute `_compute_sh_absence_info` |  |


**`hr.employee.public`** - MODIFIED - `models/employee_absence.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_absence_info` | Char |  | compute `_compute_sh_absence_info` |  |


**`hr.department`** - MODIFIED - `models/hr_department.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `deputy_id` | Many2one |  |  | -> `hr.employee`, tracked |
| `manager_ids` | Many2many |  |  | -> `hr.employee` |
| `sh_head_title` | Char |  |  |  |
| `sh_heads_html` | Html |  | compute `_compute_sh_heads_html` |  |
| `sh_headcount` | Integer |  | compute `_compute_sh_headcount` |  |

- `hr.job` - MODIFIED - `models/hr_department.py`: no fields (methods only)

**`hr.employee`** - MODIFIED - `models/hr_employee.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_manager_ids` | Many2many |  | compute `_compute_sh_manager_ids` | -> `hr.employee` |
| `sh_co_manager_ids` | Many2many |  | compute `_compute_sh_manager_ids` | -> `hr.employee` |
| `sh_my_team` | Boolean |  | compute `_compute_sh_my_team` |  |
| `sh_head_user_ids` | Many2many |  | compute `_compute_sh_head_user_ids` | -> `res.users` |
| `sh_under_me` | Boolean |  | compute `_compute_sh_under_me` |  |
| `sh_extra_job_ids` | Many2many |  |  | -> `hr.job` |
| `sh_leave_approval_path` | Char |  | compute `_compute_sh_leave_approval_path` (`leave_approval_flow.py`) | group `hr.group_hr_user`; „ახლა ამტკიცებს“ - who approves the employee's time off now (D-22 update, `steelhouse_hr` 70) |
| `sh_leave_approver_ids` | Many2many |  |  | -> `res.users` (internal), group `hr.group_hr_user`, table `sh_hr_employee_leave_approver_rel`; filled -> exactly these people (a person on leave -> his deputy) give the first approval of the employee's time off, then the type's responsible; empty -> chart rules (D-22, `steelhouse_hr` 69) |


**`hr.employee.public`** - MODIFIED - `models/hr_employee.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_manager_ids` | Many2many |  | compute `_compute_sh_manager_ids` | -> `hr.employee.public` |
| `sh_co_manager_ids` | Many2many |  | compute `_compute_sh_manager_ids` | -> `hr.employee.public` |
| `sh_my_team` | Boolean |  | compute `_compute_sh_my_team` |  |


**`steelhouse.leave.delegation`** - NEW - `models/hr_leave.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `leave_id` | Many2one | yes |  | -> `hr.leave` |
| `employee_id` | Many2one |  | related `leave_id.employee_id` | stored |
| `department_id` | Many2one | yes |  | -> `hr.department` |
| `deputy_id` | Many2one |  |  | -> `hr.employee` |
| `deputy_department_id` | Many2one |  | related `deputy_id.department_id` |  |

Any employee may be picked as a deputy; the onchanges and the deputy search (`hr.employee.name_search`, context `sh_deputy_department_id` - the department's people first) read the employee's department with sudo, because on Odoo 19 it is read through `hr.version` (HR only) (19.0.1.77.0).


**`hr.leave`** - MODIFIED - `models/hr_leave.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_head_approved_user_ids` | Many2many |  |  | -> `res.users`, not copied |
| `delegation_ids` | One2many |  |  | -> `steelhouse.leave.delegation`, not copied |

- `hr.leave.type` - MODIFIED - `models/hr_leave.py`: no fields (methods only)

**`res.company`** - MODIFIED - `models/leave_approval_flow.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_hr_user_id` | Many2one |  |  | -> `res.users` |


**`hr.leave`** - MODIFIED - `models/leave_approval_flow.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_no_head` | Boolean |  | compute `_compute_sh_no_head` |  |
| `sh_approval_path` | Char |  | compute `_compute_sh_approval_path` |  |
| `sh_stage1_user_ids` | Many2many |  |  | -> `res.users` (`sh_hr_leave_stage1_user_rel`), readonly, not copied; first approvers stored by `_sh_store_approvers` on create / employee, type, state change - only added, never removed (19.0.1.66.0, D-16) |

- `hr.leave`, `hr.leave.allocation` - MODIFIED - `models/leave_auditlog_flush.py`: `create` ends with `env.flush_all()` (D-15), no fields.
- `hr.employee` - MODIFIED - `models/leave_approval_flow.py`: `sh_leave_ids` (One2many -> `hr.leave`, used by the allocation approver rule).

- `hr.leave.allocation` - MODIFIED - `models/leave_approval_flow.py`: no fields (methods only)

**`steelhouse.leave.balance`** - NEW - `models/leave_balance.py` (SQL view; since 19.0.1.72.0 a request that crosses the end of a period is split - each period gets the working days of the employee's schedule inside it, public holidays excluded, as Odoo takes them from the allocations, D-35)

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `employee_id` | Many2one |  |  | -> `hr.employee` |
| `user_id` | Many2one |  |  | -> `res.users` |
| `department_id` | Many2one |  |  | -> `hr.department` |
| `leave_type_id` | Many2one |  |  | -> `hr.leave.type` |
| `sequence` | Integer |  |  |  |
| `requires_allocation` | Boolean |  |  |  |
| `period_from` | Date |  |  |  |
| `period_to` | Date |  |  |  |
| `status` | Selection |  |  |  |
| `allocated` | Float |  |  |  |
| `used` | Float |  |  |  |
| `pending` | Float |  |  |  |
| `remaining` | Float |  |  |  |
| `burned` | Float |  |  |  |


**`hr.leave.type`** - MODIFIED - `models/leave_report.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_report_kind` | Selection |  |  |  |

- `sh.leave.report` - NEW (abstract) - `models/leave_report.py`: no fields (methods only); cuts month / type / state / list (D-28: one line per request - first name, last name, position, period, status, the direct head's approval)
- `report.steelhouse_hr.report_sh_leave` - NEW (abstract) - `models/leave_report.py`: no fields (methods only)

**`hr.leave.type`** - MODIFIED - `models/leave_rules.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_calendar_days` | Boolean |  |  |  |
| `sh_ignore_mandatory_days` | Boolean |  |  |  |
| `sh_quarter_days` | Float |  |  |  |


**`hr.employee`** - MODIFIED - `models/leave_rules.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_quarter_start` | Date |  |  |  |
| `sh_quarter_next_day` | Boolean |  |  |  |


**`hr.leave.allocation`** - MODIFIED - `models/leave_rules.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_quarter_start` | Date |  |  | not copied |

- `hr.leave` - MODIFIED - `models/leave_rules.py`: no fields (methods only)

**`hr.leave.mandatory.day`** - MODIFIED - `models/mandatory_day_monthly.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_repeat_monthly` | Boolean |  |  |  |
| `sh_template_id` | Many2one |  |  | -> `hr.leave.mandatory.day` |


**`res.users`** - MODIFIED - `models/notification_channel.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_notify_email_too` | Boolean |  |  |  |
| `sh_notification_channel` | Selection |  | compute `_compute_sh_notification_channel` |  |

- `mail.thread` - MODIFIED (abstract) - `models/notification_channel.py`: no fields (methods only)
- `mail.notification` - MODIFIED - `models/notification_channel.py`: no fields (methods only)

**`res.users`** - MODIFIED - `models/user_own_wage.py` (D-46, 19.0.1.75.0)

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_own_wage` | Monetary |  | compute `_compute_sh_own_wage` (sudo) | not stored; `hr.version.wage` of the user's current version, only for the user himself or an HR administrator; in `SELF_READABLE_FIELDS` |
| `sh_own_wage_currency_id` | Many2one `res.currency` |  | compute `_compute_sh_own_wage` |  |

- `hr.department` - MODIFIED - `models/department_page.py` (D-47, 19.0.1.76.0): no fields; `_search_has_read_access` matches every department for an internal user

### Module `steelhouse_hr_tasks`

HR processes (vacancy, hiring, dismissal) as tasks on the board „კადრები“ (`project_sh_hr`, `sh_code` HR). D-10, D-11, D-12.

**`project.task`** - MODIFIED - `models/task_hr_process.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `sh_hr_kind` | Selection |  |  | choices from `steelhouse.hr.kind` (`_sh_hr_kind_selection`: vacancy / hire / dismissal + `k<id>` of the templates HR creates, D-14), not copied |
| `sh_hr_state` | Selection |  |  | new / director / approved / payment / done / refused, `group_expand`, tracked |
| `sh_hr_refuse_reason` | Text |  |  | tracked, not copied |
| `sh_hr_author_id` | Many2one |  |  | -> `res.users`, readonly („მომთხოვნი“) |
| `sh_hr_is_director`, `sh_hr_is_manager` | Boolean |  | compute `_compute_sh_hr_roles` |  |
| `sh_hr_missing` | Char |  | compute `_compute_sh_hr_missing` | labels of the empty required fields |
| `sh_hr_subtask_ids` | Many2many |  | compute (`child_ids`) | shown in the HR block (task_flow hides the sub-tasks tab) |
| `sh_hr_required_fnames` | Char |  | compute | `,a,b,` - drives `required=` on the form |
| `sh_hr_kind_id` | Many2one |  | compute, stored, `readonly=False` | -> `steelhouse.hr.kind` |
| `sh_hr_properties` | Properties |  |  | definition `sh_hr_kind_id.properties_definition` - the fields HR created |
| `sh_hr_skip_rule_ids` | Many2many |  |  | -> `steelhouse.hr.subtask.rule` („არ არის საჭირო“) |
| `sh_hr_position` … `sh_hr_property` | Char / Text / Date / Binary / Many2one |  |  | built-in process fields (`CANDIDATES`, `models/hr_constants.py`); `sh_hr_org_code` related to the legal entity |
| `sh_hr_need_lawyer`, `sh_hr_need_accountant`, `sh_hr_need_security` | Boolean |  |  | legacy (before 19.0.1.10.0), not on the form |

**`steelhouse.hr.task.config`** - NEW (singleton `_sh_get`) - `models/hr_task_config.py`: `hr_manager_ids`, `director_id`, `timekeeping_user_ids` / `security_user_ids` (legacy), `legal_entity_ids`, `subtask_ids`, `kind_ids` (One2many -> `steelhouse.hr.kind`), `kind_id` (the template of the open tab; empty = „ადამიანები“), `kind_required_field_ids` / `kind_subtask_ids` (related to `kind_id`, editable), `kind_is_builtin` (related). `_get_view` adds one tab button per template; `action_sh_pick_kind`, `action_sh_open_kind`, `action_sh_archive_kind`, `action_sh_delete_kind` (both reload the page), `action_sh_new_kind`. The per-process `<kind>_field_ids` / `<kind>_subtask_ids` were removed in 19.0.1.22.0.

**`steelhouse.hr.subtask.rule`** - NEW: `kind_id` (required, -> `steelhouse.hr.kind`, cascade), `kind` (stored related code), `sequence`, `name`, `assignee` (only `users`), `user_ids`, `optional`, `active`.

**`steelhouse.legal.entity`** - NEW: `name`, `code`, `sequence`, `active`.

**`steelhouse.hr.field`** - NEW: `kind_id` (-> `steelhouse.hr.kind`, cascade; empty only until a new template is saved), `kind` (stored related code), `sequence`, `fname` (built-in field) or `pname` (`shx<id>`, a created one), `name`, `ftype` (char / text / date / integer / boolean). A built-in one cannot be deleted; `action_sh_delete` (trash button in the „ძიება“ window) deletes a created one.

**`steelhouse.hr.kind`** - NEW: a request template (D-14) - `kind` (code: vacancy / hire / dismissal or `k<id>`), `name`, `sequence`, `active`, `config_id`, `is_builtin` (compute), `field_ids`, `required_field_ids` (Many2many, `sh_hr_kind_required_field_rel`), `subtask_ids`, `menu_id` / `action_id` (its item in „ახალი მოთხოვნა“, made by `_sh_make_menu` for a new one, kept in step by `_sh_sync_menu`), `properties_definition` rebuilt by `_sh_rebuild` from the created fields (label + ` *` when required). A built-in one or one with requests is not deleted (`_sh_check_unlink`); create / write / unlink clear the view cache (tab line).

**`steelhouse.hr.refuse.wizard`** - NEW (transient): `task_id`, `reason` (required).

### Module `steelhouse_elearning`

Courses on top of standard eLearning (`website_slides`, `hr`, `mass_mailing_slides`). D-33 (features), D-34 (look), D-37 (quiz from Word). 19.0.1.27.0.

| model | field / method | type | notes |
|---|---|---|---|
| `slide.channel` | `sh_deadline`, `sh_reminder_days` (3), `sh_reminder_sent_for` | Date / Integer / Date | `models/channel_deadline.py`; `_sh_notify_members` (Odoo notification by the user's setting), `_sh_cron_deadline_reminder` |
| `slide.channel` | `sh_enroll_all_employees` | Boolean, compute / inverse | over `enroll_group_ids` + `base.group_user`; hidden in the form |
| `slide.channel` | `visibility` | Selection redefined | without „link“ (`models/channel_visibility.py`) |
| `slide.channel` | `sh_cover_icon` | Selection (cap, users, user, question, document, book, video, shield, cogs, star) | cover without image: gradient by `color` + icon, `_sh_cover_classes()` (`models/channel_cover.py`); not in the form since 19.0.1.22.0 (default cap) |
| `slide.slide` | `sh_publish_date` | Datetime | a future date keeps `is_published` off; `_sh_cron_publish_scheduled` (`models/slide_publish_date.py`) |
| `slide.slide` | `sh_quiz_feedback` (always / after / never), `sh_quiz_feedback_after` (3) | Selection / Integer | `_sh_quiz_feedback_hidden(attempts)` (`models/slide_quiz_feedback.py`) |
| `slide.slide` | `sh_channel_color` | Integer, related `channel_id.color` | content kanban tile |
| `slide.question` | `sh_multiple_answers` | Boolean | several answers; constraint: off = exactly one right answer (`models/slide_question_multi.py`) |
| `steelhouse.quiz.import` (NEW, transient) | `slide_id`, `file`, `filename`, `mode` (add / replace), `question_count`; `action_import`; `slide.slide.action_sh_quiz_import` | wizard | Word .docx -> `slide.question` + `slide.answer` (`wizard/quiz_import.py`, D-37); access: eLearning officers |
| `slide.channel.invite` | `sh_all_employees`, `sh_department_ids` (child_of), `sh_employee_ids`, `sh_recipient_count` | wizard fields | `action_invite` enrolls and notifies (`wizard/channel_invite_people.py`) |
| `steelhouse.course.message` | `channel_id`, `sh_only_unfinished`, `body` (Text), `recipient_count`, `action_send` | NEW transient | replaces „Contact Attendees“ (`action_mass_mailing_attendees`) |

Controller `controllers/main.py` (`WebsiteSlides`): `slide_view` - a video opens in the fullscreen player (the only place that tracks its end), a non-video documentation content is marked done on opening; `_get_slide_quiz_data` adds `sh_multiple_answers`; `slide_quiz_submit` - a several-answers question is right only with exactly all right answers, per-question result hidden by `sh_quiz_feedback`, `sh_total` / `sh_wrong` for the score line.

### Module `steelhouse_project`


**`project.task`** - MODIFIED - `models/project_task.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `responsible_id` | Many2one |  |  | -> `res.users`, tracked |
| `reviewer_id` | Many2one |  |  | -> `res.users`, tracked, not copied |
| `sh_stage_key` | Selection |  | compute `_compute_sh_stage_key` | stored |
| `date_deadline_original` | Datetime |  |  | not copied |
| `deadline_extension_count` | Integer |  |  | not copied |
| `extension_request_ids` | One2many |  |  | -> `steelhouse.task.extension.request`, not copied |
| `has_pending_extension` | Boolean |  | compute `_compute_has_pending_extension` | stored |
| `deadline_reminder_sent` | Boolean |  |  | not copied |
| `overdue_notified` | Boolean |  |  | not copied |
| `evidence_required` | Boolean |  |  |  |
| `hold_reason` | Text |  |  | tracked, not copied |
| `resume_date` | Date |  |  | tracked, not copied |
| `last_return_reason` | Text |  |  | tracked, not copied |
| `return_count` | Integer |  |  | not copied |
| `cancel_reason` | Text |  |  | tracked, not copied |
| `date_done` | Datetime |  |  | not copied |
| `done_on_time` | Boolean |  | compute `_compute_done_on_time` | stored |
| `done_within_original` | Boolean |  | compute `_compute_done_on_time` | stored |


**`steelhouse.task.extension.request`** - NEW - `models/task_extension_request.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `task_id` | Many2one | yes |  | -> `project.task` |
| `requested_by_id` | Many2one | yes |  | -> `res.users` |
| `old_deadline` | Datetime |  |  |  |
| `new_deadline` | Datetime | yes |  |  |
| `reason` | Text | yes |  |  |
| `state` | Selection | yes |  |  |
| `decided_by_id` | Many2one |  |  | -> `res.users` |
| `decision_date` | Datetime |  |  |  |


**`steelhouse.task.extension.wizard`** - NEW (wizard) - `wizard/task_extension_wizard.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `task_id` | Many2one | yes |  | -> `project.task` |
| `current_deadline` | Datetime |  | related `task_id.date_deadline` |  |
| `new_deadline` | Datetime | yes |  |  |
| `reason` | Text | yes |  |  |


**`steelhouse.task.reason.wizard`** - NEW (wizard) - `wizard/task_reason_wizard.py`

| field | type | required | compute/related | notes |
|---|---|---|---|---|
| `task_ids` | Many2many | yes |  | -> `project.task` |
| `mode` | Selection | yes |  |  |
| `reason` | Text | yes |  |  |
| `resume_date` | Date |  |  |  |

## Business logic

| # | Rule | Trigger | Condition | Action | AC | Standard coverage |
|---|---|---|---|---|---|---|
| B-1 | Stage kind drives the state | `project.task.write(stage_id)` | stage has `sh_kind` | state follows the stage and back (`models/project_task.py`) | AC-2, AC-3 | custom: standard stages carry no meaning (D-2) |
| B-2 | Accept | button `action_sh_accept` | user in `user_ids`, kind `new`, not waiting | stage -> `in_progress` (19.0.1.180.0: accepting starts the work; `accepted` stages archived) | AC-2 | custom (D-2) |
| B-3 | Mark done | button `action_sh_mark_done` | user in `user_ids`, kind `accepted` / `in_progress` / `returned` | stage -> `review`; evidence required when the task asks for it; when the user is also one of the reviewers it goes on to `done` at once (B-43); the button is hidden on a main task while a step is open (`sh_step_wait`, 207) | AC-3 | custom (D-2, D-36) |
| B-4 | Review | `action_sh_review_ok`, `sh_approval_approve`, `sh_approval_reject(reason)` | user in `reviewer_ids` or project administrator | `done` (with the final wizard) or `returned` with a reason | AC-3, AC-4, AC-5 | custom (D-2) |
| B-5 | Reasons | stage change to `on_hold` / `returned` / `cancelled` | - | wizard `steelhouse.task.flow.wizard`, reason required | AC-4 | custom (D-2) |
| B-6 | Sequence lock | `write(stage_id)` to `accepted` / `in_progress` / `review` / `done` | task has an open previous task (`depend_on_ids`) | `UserError` listing the previous tasks (`models/task_chain.py`) | AC-7 | standard: task dependencies (`depend_on_ids`), partial - standard does not block the stage (D-3) |
| B-7 | Main task | - | task has previous tasks and no next task (`_sh_is_main`) | never "waiting"; cannot go to `review` while a step or sub-task is open (`models/task_chain_main.py`, `task_chain_check.py`) | AC-6 | custom (D-3) |
| B-8 | Same step | `sh_chain_create(parallel_ids)`, `sh_chain_move(mode='into')` | - | tasks linked by `sh_parallel_ids` share previous and next tasks | AC-8 | custom (D-3) |
| B-9 | Move a step | `sh_chain_move(task_id, mode, target_level)` | user may write the task the tab is on | re-links `depend_on_ids`; an arrow over the place the step left is dropped when another path covers it (19.0.1.177.0) | AC-8 | custom (D-3) |
| B-10 | Hold and resume | button „განახლება“ or the stage leaves `on_hold` for a working stage | - | task goes back to the stage before the hold (D-44; open steps / HR before approval: `new`) (`models/task_hold.py`) | AC-11 | custom (D-2, D-44) |
| B-11 | Let the next start | `action_sh_allow_next` / `action_sh_continue` | every open previous task of the next one is on hold; user is performer / main responsible / reviewer of the held task or project administrator | `sh_continue_ok = True` on the next task; note on both | AC-10 | custom (D-6) |
| B-12 | Start request | `action_sh_request_start` | task has an open previous task, is not a main task, user is its performer / main responsible; no request waiting; last request older than 1 h | `sh_start_request_state = waiting`, asker and date set; a message with a notification and a link to „დადასტურებები“ goes only to the deciding person (B-44); an asker who is the deciding person is allowed at once (`models/task_start_request.py`, 209); the button is on the task form only, the card shows „დაწყება მოთხოვნილია - ელოდება გადაწყვეტილებას“ | AC-12 | custom (D-39) |
| B-13 | Who sees a task | global rule `rule_sh_task_department` | not project administrator, not `sh_see_all_tasks` | own jobs (`sh_party_user_ids`), created, `sh_job_viewer_ids`, people and departments given on "დავალებების ხილვა" | AC-13 | custom - standard alternative not recorded (D-4) |
| B-14 | Who changes a task | global rule `rule_sh_task_department_write` | not project administrator | performer, main responsible, reviewer, creator, head of the task's department | AC-14 | custom (D-4) |
| B-15 | Steps off the boards | `web_search_read` / `web_read_group` on `project.task` | no explicit ids in the domain | steps (`sh_is_step`) hidden; a performer still sees his own (`models/task_card_lists.py`) | AC-1, AC-9 | custom (D-3) |
| B-16 | Repeat on a date | cron `ir_cron_sh_repeat` (hourly) | task marked repeating | next task created without a deadline - also its sub-tasks and sequence steps; work start = the day of creation (210) (`models/task_repeat.py`) | - | standard: recurring tasks - reason for custom not recorded |
| B-17 | Overdue and escalation | cron `ir_cron_sh_overdue_notify` (hourly) | deadline passed | notifications (`models/task_overdue.py`, `task_notify.py`) | - | not recorded |
| B-18 | Weekly digest | cron `ir_cron_sh_weekly_digest` (daily) | - | summary message per user (`models/task_notify.py`) | - | not recorded |
| B-19 | Personal columns | cron `ir_cron_sh_place_personal` (daily) | - | "ჩემი დავალებები" columns by creation date (`models/task_personal.py`) | AC-1 | standard: personal stages, partial |
| B-20 | Time off approval order | `hr.leave` approval (`models/leave_approval_flow.py`) | - | first approval by the head(s) of the unit right under the company, then the company heads | AC-16 | standard: time off validation by manager / officer, partial - several equal heads (D-5) |
| B-21 | Deputies | cron `cron_sync_leave_approvals` (hourly) | approver is on time off with a delegation | approval activities move to the deputy and back | AC-16 | custom (D-5) |
| B-22 | Quarter allocations | cron `cron_quarter_allocations` (daily) | - | time off days granted per quarter - the current one and the next ones starting within a year, at most 4 (`_sh_next_quarters`, 19.0.1.72.0, D-35; a current quarter given by hand counts); balance kept per period (`steelhouse.leave.balance`) | - | standard: accrual plans - reason for custom not recorded |
| B-23 | Monthly mandatory days | cron `cron_mandatory_days_monthly` (daily) | - | `hr.leave.mandatory.day` generated every month | - | not recorded |
| B-24 | HR request created | `project.task.create` with `sh_hr_kind` | - | created via sudo on the board „კადრები“; departments = that board, assignees / reviewers = HR managers, extra viewers = author + director; `sh_hr_kind_id` set (`models/task_hr_process.py`) | - | custom (D-12) |
| B-25 | Required fields of a request | `@api.constrains` `_check_sh_hr_required` | main request, not during module install / upgrade | not saved while a required built-in or created field is empty | - | custom (D-10, D-11) |
| B-26 | Send to the director | `action_sh_hr_send` | HR manager, nothing missing | `sh_hr_state` director, activity to the director | - | custom (D-10) |
| B-27 | Approve / refuse | `action_sh_hr_approve` / `action_sh_hr_refuse` (wizard) | director only | approve: stage in_progress, sub-tasks from the rules minus the skipped ones, their people become extra viewers; refuse: reason required, `sh_hr_state` refused | - | custom (D-10) |
| B-28 | Stage moves of an HR request | `project.task.write(stage_id)` | before approval / after refusal | refused; done -> `sh_hr_state` done | - | custom (D-10) |
| B-29 | A template is created / renamed / archived | `steelhouse.hr.kind.create` / `write` | HR officer | new one: code `k<id>`, window action + menu item under „ახალი მოთხოვნა“; name / order / active follow to the menu item | - | custom (D-14) |
| B-30 | A template is deleted | `steelhouse.hr.kind.unlink` | not built-in, no request with it | its fields, rules, menu item and action are deleted; otherwise archive | - | custom (D-14) |
| B-31 | Who may open a time off request | `rule_hr_leave_approver`, `rule_hr_leave_allocation_approver_read` | - | a first approver (`sh_stage1_user_ids`) or a responsible of the type reads / approves it; first approvers read the employee's allocations | AC-16 | custom (D-16) |
| B-32 | Progress in the shared chat | `project.task.write` (a step / sub-task becomes done) | not a template, the part belongs to a main task / parent | OdooBot posts into the chat of the whole task a short plain message (since 193): „შესრულებულია n/m (p%)“, what was finished, up to three parts that can be worked on now (name, performer, deadline), how many are left, a request line (`models/task_chat_progress.py`) | - | custom: built on the module's own shared chat |
| B-33 | Change of the main responsible | field `sh_responsible_id` on the form (widget `sh_responsible`) -> `project.task.web_save` | saved task with a responsible; user is the responsible, an assignee, a reviewer or an administrator; reason given | the new responsible is written as superuser apart from the rest of the save; a row in `steelhouse.task.responsible.change`; the former one leaves the shared chat; notice with the reason to the new one | - | custom (D-17) |
| B-34 | Change of the assignees | `project.task.web_save` with `user_ids` (dialog from `FormController.onWillSaveRecord`) | saved task that already has assignees; reason given | saved; one `assignee` row per person taken off / put on | - | custom (D-17) |
| B-35 | No reason - no change | `project.task.web_save` | B-33 / B-34 without `sh_handover_reason` | `UserError` | - | custom (D-17) |
| B-36 | The department follows the responsible | `project.task.write(sh_responsible_id)` | a change (not the first responsible), no `project_id` in the same write, no context `sh_dept_chosen`; the new one does not work in / below and does not head the task's department | `project_id` -> the board of his department (nearest above with a board); `sh_number` kept (`models/task_department.py`) | - | custom (D-18) |
| B-37 | A step of another department is a card of its own | `web_search_read` / `web_read_group`, department board (not on „მთავარი დავალებები“ since 189, D-20) | `sh_step_foreign` | the step is not hidden inside its main task's card - a filter by department finds it | - | custom (D-18) |
| B-38 | „მთავარი დავალებები“ shows main tasks only | action `action_sh_all_tasks` (button on the departments page, menu "ყველა დავალება", `project.action_view_all_task`) | - | domain `sh_is_step = False`: no step cards on this page, also not the viewer's own or another department's (`views/all_tasks_views.xml`) | - | custom (D-20) |
| B-39 | The user's own step in the sequence tab | `sh_chain_data` -> widget `sh_task_chain` | the viewer performs or is main responsible of a step (never the main task) | node flag `mine`: the card is bold in dark lilac with the tag „შენი დავალება“, the tab opens scrolled to the first unfinished one, a click opens the step as a task (`static/src/task_chain`) | - | custom (D-20) |
| B-40 | The viewer's own step on the main task's card | kanban card of a main task (`sh_my_step_state`) | the viewer has an open step in its sequence that is not with the reviewer | one line without opening the list: „დასარედაქტირებელი“ (red, the step was sent back) / „შესასრულებელი“ (green, can be worked on) / „მოლოდინში“ + "N. name" (`models/task_card_lists.py`) | - | custom (D-21) |
| B-41 | The lists on a card are whole | widget `sh_card_lists` | - | every sub-task / step is listed, no cap (`static/src/card_lists`) | AC-9 | custom (D-19) |
| B-42 | A step is marked done on its own card | switch on the step card (`sh_chain_toggle_done`), widget `sh_task_chain` | the viewer is the step's assignee / main responsible, the main responsible of the opened task or a project administrator | that step only goes to `review`; while a previous step is open the switch is shown locked (`check_locked`, 19.0.1.207.0) - before it was hidden; the form's „✔ შესრულებულია“ of a main task is hidden while a step is open | AC-6, AC-7 | custom (D-3) |
| B-43 | A reviewer who marks the task done confirms it | `write(stage_id)` to `review` (form button, card moved), `sh_chain_toggle_done` | the user is in `reviewer_ids` of the task (not superuser, not a template) | the task passes `review` and goes on to `done` in the same call (`sh_done_user_id`, `sh_done_date`, chatter note „დადასტურდა ავტომატურად“); no notice to the other reviewers; no final-project dialog (`models/task_self_review.py`, 19.0.1.208.0) | AC-3 | custom (D-36) |
| B-44 | Start request is decided in „დადასტურებები“ | `sh_start_allow`, `sh_start_refuse(reason)` (app group „დაწყების მოთხოვნები“; „▶ დაშვება“ on the task form) | request waits; user = main responsible of the main task the step belongs to (a task outside a main task: main responsible of its open previous tasks; without one - their reviewers, then the author) or an administrator | allow: state `allowed` - the open previous tasks no longer block the task (start, review, done; state `04_waiting_normal` -> `01_in_progress`), the main task still waits for all its steps (B-36 unchanged); refuse: reason required, state `refused`, the task keeps waiting; the asker is notified either way; my waiting requests are in „ჩემი გაგზავნილი“, decisions in „ისტორია“ | - (AC-12 text is older, PRD open question 16) | custom (D-39) |
| B-45 | Department page lists own departments | search of `project.project` with `sh_dept_page` or the page's domain | user is not project administrator / „ყველა დავალებას ხედავს“ | only boards of the departments on „დავალებების ხილვა → დეპარტამენტები“ (+ sub-departments) and boards with a visible task; the task's field „დეპარტამენტი“ still offers all (`models/project_department_page.py`) | AC-13 | custom (D-43) |
| B-46 | Column „შეჩერებული“ | card dropped into / out of `sh_phase = hold`; hold / resume of a task | - | drop in opens the hold dialog, drop out = resume; the assignees' personal stage moves to „შეჩერებული“ and back to the stage before (`models/task_personal_hold.py`) | AC-11 | custom (D-45) |
| B-47 | Own wage in the profile | read of `res.users.sh_own_wage` | reader is the user himself or HR administrator | wage of the current contract version, otherwise 0 (`models/user_own_wage.py`) | - | custom (D-46) |
| B-48 | Employees -> Departments lists every department | search of `hr.department` with `has_read_access` (action `hr.hr_department_kanban_action`) | internal user | every department of the company (view only; editing still needs HR rights); task boards (B-45) unchanged (`steelhouse_hr/models/department_page.py`) | - | custom (D-47) |

## Standard-first check

| Requirement | Standard feature checked | Covers it? | If no -> custom approach + DECISIONS ref |
|---|---|---|---|
| Stages with a fixed meaning, review by the author | project stages, task state | partial | `project.task.type.sh_kind` + buttons (D-2) |
| Tasks one after another, across departments | task dependencies (`depend_on_ids` / `dependent_ids`) | partial | built on the standard dependencies, widget and lock on top (D-3) |
| Who sees which task | project privacy, followers, record rules | not recorded | global record rules + `sh_party_user_ids` (D-4) - **justification not recorded** |
| Several equal heads of a department | `hr.department.manager_id` (one) | no | `manager_ids` (D-5) |
| Audit log | - | no | OCA `auditlog` (D-1) |
| Asking to start a waiting step | activities (`mail.activity`), @mention in the chatter | not recorded | `action_sh_request_start` (D-6) - **justification not recorded** |
| Repeating tasks | standard recurring tasks | not recorded | `models/task_repeat.py` - **justification not recorded** |
| Time off days per quarter | accrual plans | not recorded | `cron_quarter_allocations` - **justification not recorded** |
| HR processes: required data, director approves / refuses, sub-tasks | `hr_recruitment`, onboarding / offboarding plans, task templates (Approvals - Enterprise) | no | `steelhouse_hr_tasks` (D-10) |
| HR adds fields to a process himself | Studio (not allowed), `ir.model.fields` (HR cannot read it), task properties of a project | partial | Odoo properties on the task, definition kept per process by the module (D-11) |
| HR creates request templates himself | task templates (`is_template`), Studio (not allowed) | no | `steelhouse.hr.kind` as the template, menu items made by the module (D-14) |
| The one who approves a time off request can open it | `hr_holidays` rules (officer / the card's approver `leave_manager_id`) | partial | stored first approvers + record rules (D-16) |
| Time off saved while OCA `auditlog` logs it | - (conflict between `auditlog` and the approval activity) | no | flush at the end of `create` (D-15) |
| The one a task was given to passes it on, with a reason, counted in a report | field tracking, automated action, OCA `auditlog` | no | `steelhouse.task.responsible.change` + `web_save` (D-17) |
| A step stands on the board of the department that does it | automated action, `hr` department of the user | no | `models/task_department.py` (D-18) |
| The whole list on a task card; no "button" shortcut in the text editor | - (own widget); `html_editor` has no setting for the quick buttons | no | widget without a cap, one style rule (D-19) |
| A page with main tasks only; the user's own step found at a glance in the sequence | - (own action and own widget) | no | action domain + `mine` in `sh_chain_data` (D-20) |
| A person sees on the main task's card that the turn of his step has come | kanban card shows fields of its record only; activities and the inbox tell it once, not as the state of the card | no | `sh_my_step_state` / `sh_my_step_text` (D-21) |
| HR names who approves one employee's time off first | the card's `leave_manager_id` (one person, rewritten when the manager changes), `leave_validation_type` (per type) | no | `hr.employee.sh_leave_approver_ids` (D-22) |
| Every employee chooses any department on a new task | record rule on `project.project` (configuration) | yes | one more leaf in `rule_sh_project_department`, no code (D-23) |
| The creator chooses the reviewers of a task | standard field `reviewer_ids` | yes | `readonly` removed from our own view, no code (D-24) |
| A sub-task / a sequence step has one assignee | `user_ids` (many2many, no maximum), `many2many_avatar_user` (no limit), automated action (cannot refuse with a message) | no | constraint + onchange in `models/task_one_assignee.py` (D-25) |
| The app icon is the company's mark | `web.web_app_name` (name only); manifest / iPhone icons are fixed paths | no | `controllers/app_icon.py` + `views/app_icon_templates.xml` (D-26) |
| The people of the steps are assignees of the main task | dependencies do not touch `user_ids`; automated action cannot follow the chain nor undo | no | `steelhouse.task.step.assignee` + `models/task_step_assignees.py` (D-27) |
| Knowledge base: videos, company information, internal rules, manuals | Knowledge (Enterprise), OCA `document_page` (no video / progress), files on the home page | yes | standard eLearning `website_slides` + `deploy/setup_elearning.py`, no code (D-29) |
| HR's list of time off requests with position and the head's approval | „მენეჯმენტი“ list + saved export (one name field, Excel only, no partial approvals) | partial | fourth cut „სიით“ of `sh.leave.report`, no new field (D-28) |
| Invite by department / everyone, publish switch and time, course deadline + reminder | „Add Attendees“ (partners one by one), „Auto Enroll Groups“, `is_published` on the website page, automated actions | partial | `steelhouse_elearning` (D-33) |
| Completion only by the system; quiz answers not shown by try; several right answers | `can_self_mark_completed`, quiz shows right / wrong after every try, one answer per question; survey „Certification“ (multiple choice, separate app) | no | controller + template inherits in `steelhouse_elearning` (D-33 updates) |
| Courses look as the owner's visuals / the task app | website theme options, backend has no per-app theme | no | SCSS + kanban / template inherits, body class only in the app (D-34) |
| Time off: weekend workers, holidays, future quarters | working schedule on the card (weekends counted - standard), public holidays (data), allocations split by date (standard) | yes / partial | schedules and holidays = configuration; quarters a year ahead in `_sh_sync_quarter_allocations`, split in `steelhouse.leave.balance` (D-35) |
| Quiz from a Word file | eLearning: questions typed one by one; Odoo „Import“ (Excel / CSV, column format) | partial | wizard `steelhouse.quiz.import` (D-37) |
| No sharing, no website editing for HR | website editor rights come with the eLearning groups (`website.group_website_restricted_editor`); no setting hides „Share“ | no | template inherits, CSS, `website.WebsiteSystrayItem` extension (D-34 update) |
| An employee creates a project from the task field | many2one quick create (needs create right) | partial | `name_create` with context + create row for users (D-30) |
| The main task waits for its steps | dependencies „waiting“ (main task taken out of it on purpose) | no | `models/task_step_wait.py` (D-31) |
| A step's sheet without the main task's fields | `invisible` on the inherited view | yes | view only (D-32) |
| A reviewer who is also the doer does not confirm his own work | Community has no approval step on `project.task` (reviewer, „შემოწმებაზე“, „დადასტურებები“ are this module's flow); automated action on the stage (does not know who pressed, skips the checks) | no | `models/task_self_review.py` (D-36) |
| A waiting step asks to start and one person decides | task dependencies (`depend_on_ids`) - no request / approval; „Approvals“ app - Enterprise; activity (`mail.activity`) - a to-do without an allow / refuse result on the task | no | `models/task_start_request.py`, group in the approvals app (D-39) |
| Snowflakes over the top bar, snow on the login logo | no setting; a theme / Studio - not available | no | module `steelhouse_snow`, CSS + SVG only (D-38) |
| Configuration menus of every app in one app for the main administrator | menu parent + groups (`ir.ui.menu`) | yes | configuration only, `deploy/setup_config_app.py` (D-40) |
| One look (blue) in every app | no backend colour setting in Community; scss variables of `web` | no | module `steelhouse_theme`, scss only (D-41) |
| Everyone sees the tasks of his departments | per-person setting „დავალებების ხილვა → დეპარტამენტები“ (D-4 rules) | yes | data only, `deploy/setup_department_visibility.py` (D-42) |
| The page „დეპარტამენტები“ shows only one's own departments | record rules (boards must stay readable for the task's field, D-23) | no | `_search` override with a context key / domain (D-43) |
| Resume goes back to the stage before the hold | stage bar moves the task; no memory of the previous stage | no | `sh_pre_hold_stage_id`, button „განახლება“, hold history (D-44) |
| Column „შეჩერებული“ on boards and in „ჩემი დავალებები“ | boards grouped by `sh_phase`; personal stages know nothing of the task stage | no | `sh_phase = hold`, personal column `sh_personal_hold` (D-45) |
| An employee sees his own wage | `hr.version.wage` is HR-administrator only; profile has no wage field; no setting | no | computed `res.users.sh_own_wage` with sudo for the user himself (D-46) |
| Employees -> Departments shows the whole structure to everyone | action domain `has_read_access` (reset by an `hr` upgrade if changed); HR rights (would expose cards) | no | `hr.department._search_has_read_access` override (D-47) |
| Santa hat on the emblem, sleigh over the top bar (2026-12-13) | no setting | no | CSS + 2 SVG in `steelhouse_snow` (extends D-38; no own D entry) |
| Working schedules: Mon-Sat for weekend workers, Saturday counted in time off | `resource.calendar` on the card, time off counted by the schedule (standard) | yes | configuration 2026-12-09: three schedules, company default „ორშ-პარ 09:00-18:00“ (Milestone 6.1) |

## Views / UI

Client actions (OWL): `action_sh_task_dashboard` ("მთავარი"), `action_sh_task_approvals` ("დადასტურებები"), `action_sh_task_timeline`, `action_sh_report_deadline`, `action_sh_report_stops`, `action_sh_leave_report`.
Field / view widgets: `sh_task_chain` (tab "თანმიმდევრობა"), `sh_card_lists` (list inside a kanban card), `steelhouse_department_hierarchy`, `steelhouse_employee_hierarchy`.
Menus: `menu_sh_task_dashboard`, `menu_sh_approvals_root`, `menu_sh_recurring_tasks`, `menu_sh_report_deadline`, `menu_sh_report_stops`, `menu_sh_task_timeline_report`, `menu_sh_task_visibility` (under `project.menu_project_config`), `menu_steelhouse_leave_balance_all`, `menu_sh_leave_report`.

### Module `steelhouse_task_flow`

| file | xml id | model | type | inherits | groups |
|---|---|---|---|---|---|
| `views/all_tasks_views.xml` | `view_sh_all_tasks_search` | `project.task` | search |  |  |
| `views/project_project_views.xml` | `view_sh_department_project_kanban` | `project.project` | extension | `project.view_project_kanban` |  |
| `views/project_project_views.xml` | `view_sh_project_search_overdue` | `project.project` | extension | `project.view_project_project_filter` |  |
| `views/project_project_views.xml` | `view_sh_department_project_list` | `project.project` | extension | `project.view_project` |  |
| `views/project_project_views.xml` | `view_sh_project_form` | `project.project` | extension | `project.edit_project` |  |
| `views/project_task_type_views.xml` | `task_type_edit_steelhouse` | `project.task.type` | extension | `project.task_type_edit` |  |
| `views/project_task_type_views.xml` | `task_type_tree_steelhouse` | `project.task.type` | extension | `project.task_type_tree` |  |
| `views/project_task_views.xml` | `view_task_form_steelhouse_flow` | `project.task` | extension | `project.view_task_form2` |  |
| `views/project_task_views.xml` | `view_task_kanban_steelhouse_flow` | `project.task` | extension | `project.view_task_kanban` |  |
| `views/project_task_views.xml` | `view_task_list_steelhouse_flow` | `project.task` | extension | `project.project_task_view_tree_main_base` |  |
| `views/project_task_views.xml` | `view_task_search_steelhouse_number` | `project.task` | extension | `project.view_task_search_form` |  |
| `views/special_boards_views.xml` | `view_sh_special_task_kanban` | `project.task` | extension: grouped by `sh_phase` like the other boards (206) | `project.view_task_kanban` |  |
| `views/task_card_step_views.xml` | `view_task_kanban_sh_card_step` | `project.task` | extension | `steelhouse_task_flow.view_task_kanban_steelhouse_flow` |  |
| `views/task_final_views.xml` | `view_sh_task_final_wizard_form` | `steelhouse.task.final.wizard` | form |  |  |
| `views/task_hold_views.xml` | `view_task_form_sh_hold` | `project.task` | extension | `steelhouse_task_flow.view_task_form_steelhouse_flow` |  |
| `views/task_hold_views.xml` | `view_task_kanban_sh_hold` | `project.task` | extension | `steelhouse_task_flow.view_task_kanban_steelhouse_flow` |  |
| `views/task_hold_views.xml` | `view_project_form_sh_hold` | `project.project` | extension | `project.edit_project` |  |
| `views/task_hold_views.xml` | `view_project_kanban_sh_hold` | `project.project` | extension | `project.view_project_kanban` |  |
| `views/task_hold_views.xml` | `view_sh_project_hold_wizard` | `steelhouse.project.hold.wizard` | form |  |  |
| `views/task_stagebar_views.xml` | `view_task_form_sh_stagebar` | `project.task` | extension | `project.view_task_form2` |  |
| `views/task_start_request_views.xml` | `view_task_form_sh_start_request` | `project.task` | extension | `steelhouse_task_flow.view_task_form_steelhouse_flow` |  |
| `views/task_start_request_views.xml` | `view_task_kanban_sh_start_request` | `project.task` | extension | `steelhouse_task_flow.view_task_kanban_steelhouse_flow` |  |
| `views/task_template_views.xml` | `view_sh_task_template_wizard_form` | `steelhouse.task.template.wizard` | form |  |  |
| `views/task_template_views.xml` | `view_sh_task_templates_list` | `project.task` | list |  |  |
| `views/task_visibility_views.xml` | `view_sh_task_visibility_list` | `res.users` | list |  |  |
| `views/task_visibility_views.xml` | `view_sh_task_visibility_search` | `res.users` | search |  |  |
| `wizard/task_flow_wizard_views.xml` | `view_task_flow_wizard_form` | `steelhouse.task.flow.wizard` | form |  |  |
| `views/task_handover_views.xml` | `view_sh_responsible_change_list` | `steelhouse.task.responsible.change` | list |  | create / edit / delete off |
| `views/task_handover_views.xml` | `view_sh_responsible_change_search` | `steelhouse.task.responsible.change` | search |  | filters by kind; group by task, from, to, who, department, month |
| `views/task_handover_views.xml` | `view_sh_responsible_change_pivot`, `view_sh_responsible_change_graph` | `steelhouse.task.responsible.change` | pivot, graph |  | action `action_sh_responsible_change`, menu `menu_sh_responsible_change` (Reporting) |
| `views/all_tasks_views.xml` | `action_sh_all_tasks` | `project.task` | action |  | named „მთავარი დავალებები“ since 189 (was „პროექტები“); also opened by the menu "ყველა დავალება" and `project.action_view_all_task`; main tasks only - no steps (D-20) |
| `static/src/task_handover/` | widget `sh_responsible`, `ShHandoverDialog` | `project.task` | field widget + dialog |  | reason dialog; patch of `FormController.onWillSaveRecord` for `user_ids` |

### Module `steelhouse_hr`

| file | xml id | model | type | inherits | groups |
|---|---|---|---|---|---|
| `views/hr_department_hierarchy_views.xml` | `hr_department_hierarchy_view_steelhouse` | `hr.department` | extension | `hr_org_chart.hr_department_hierarchy_view` |  |
| `views/hr_department_views.xml` | `view_department_form_steelhouse` | `hr.department` | extension | `hr.view_department_form` |  |
| `views/hr_department_views.xml` | `view_department_tree_steelhouse` | `hr.department` | extension | `hr.view_department_tree` |  |
| `views/hr_department_views.xml` | `hr_department_view_kanban_steelhouse` | `hr.department` | extension | `hr.hr_department_view_kanban` |  |
| `views/hr_department_views.xml` | `view_department_filter_steelhouse` | `hr.department` | extension | `hr.view_department_filter` |  |
| `views/hr_department_views.xml` | `hr_work_location_tree_view_steelhouse` | `hr.work.location` | extension | `hr.hr_work_location_tree_view` |  |
| `views/hr_department_views.xml` | `hr_work_location_form_view_steelhouse` | `hr.work.location` | extension | `hr.hr_work_location_form_view` |  |
| `views/hr_department_views.xml` | `view_resource_calendar_tree_steelhouse` | `resource.calendar` | extension | `resource.view_resource_calendar_tree` |  |
| `views/hr_department_views.xml` | `resource_calendar_form_steelhouse` | `resource.calendar` | extension | `resource.resource_calendar_form` |  |
| `views/hr_department_views.xml` | `hr_departure_reason_view_list_steelhouse` | `hr.departure.reason` | extension | `hr.hr_departure_reason_view_list` |  |
| `views/hr_department_views.xml` | `view_hr_job_tree_steelhouse` | `hr.job` | extension | `hr.view_hr_job_tree` |  |
| `views/hr_department_views.xml` | `view_hr_job_form_steelhouse` | `hr.job` | extension | `hr.view_hr_job_form` |  |
| `views/hr_employee_hierarchy_views.xml` | `hr_employee_hierarchy_view_steelhouse` | `hr.employee` | extension | `hr_org_chart.hr_employee_hierarchy_view` |  |
| `views/hr_employee_hierarchy_views.xml` | `hr_employee_public_hierarchy_view_steelhouse` | `hr.employee.public` | extension | `hr_org_chart.hr_employee_public_hierarchy_view` |  |
| `views/hr_employee_views.xml` | `view_employee_form_steelhouse` | `hr.employee` | extension | `hr.view_employee_form` | field „სამუშაო საათები“ moved from „ხელფასები“ to „სამსახური“ (74) |
| `views/hr_employee_views.xml` | `view_employee_tree_steelhouse` | `hr.employee` | extension | `hr.view_employee_tree` |  |
| `views/hr_employee_views.xml` | `hr_employee_public_view_form_steelhouse` | `hr.employee.public` | extension | `hr.hr_employee_public_view_form` |  |
| `views/hr_employee_views.xml` | `hr_employee_public_view_tree_steelhouse` | `hr.employee.public` | extension | `hr.hr_employee_public_view_tree` |  |
| `views/hr_employee_views.xml` | `view_employee_filter_steelhouse` | `hr.employee` | extension | `hr.view_employee_filter` |  |
| `views/hr_employee_views.xml` | `hr_employee_public_view_search_steelhouse` | `hr.employee.public` | extension | `hr.hr_employee_public_view_search` |  |
| `views/hr_employee_views.xml` | `hr_kanban_view_employees_steelhouse` | `hr.employee` | extension | `hr.hr_kanban_view_employees` |  |
| `views/hr_leave_views.xml` | `hr_leave_view_form_steelhouse` | `hr.leave` | extension | `hr_holidays.hr_leave_view_form` |  |
| `views/hr_leave_views.xml` | `hr_leave_view_form_dashboard_new_steelhouse` | `hr.leave` | extension | `hr_holidays.hr_leave_view_form_dashboard_new_time_off` |  |
| `views/hr_leave_views.xml` | `hr_leave_report_calendar_view_search_steelhouse` | `hr.leave.report.calendar` | extension | `hr_holidays.hr_leave_report_calendar_view_search` |  |
| `views/hr_leave_views.xml` | `hr_leave_view_search_steelhouse` | `hr.leave` | extension | `hr_holidays.view_hr_holidays_filter` |  |
| `views/hr_leave_views.xml` | `hr_leave_view_tree_my_steelhouse` | `hr.leave` | extension | `hr_holidays.hr_leave_view_tree_my` |  |
| `views/hr_leave_views.xml` | `hr_leave_view_kanban_steelhouse` | `hr.leave` | extension | `hr_holidays.hr_leave_view_kanban` |  |
| `views/hr_leave_views.xml` | `hr_leave_view_tree_steelhouse` | `hr.leave` | extension | `hr_holidays.hr_leave_view_tree` |  |
| `views/leave_balance_views.xml` | `steelhouse_leave_balance_list` | `steelhouse.leave.balance` | list |  |  |
| `views/leave_balance_views.xml` | `steelhouse_leave_balance_search` | `steelhouse.leave.balance` | search |  |  |
| `views/leave_balance_views.xml` | `hr_leave_allocation_view_form_steelhouse` | `hr.leave.allocation` | extension | `hr_holidays.hr_leave_allocation_view_form` |  |
| `views/leave_balance_views.xml` | `hr_leave_allocation_view_form_dashboard_steelhouse` | `hr.leave.allocation` | extension | `hr_holidays.hr_leave_allocation_view_form_dashboard` |  |
| `views/leave_balance_views.xml` | `hr_leave_allocation_generate_multi_wizard_view_form_steelhouse` | `hr.leave.allocation.generate.multi.wizard` | extension | `hr_holidays.hr_leave_allocation_generate_multi_wizard_view_form` |  |
| `views/leave_balance_views.xml` | `view_holiday_status_normal_tree_steelhouse` | `hr.leave.type` | extension | `hr_holidays.view_holiday_status_normal_tree` |  |
| `views/leave_balance_views.xml` | `edit_holiday_status_form_steelhouse` | `hr.leave.type` | extension | `hr_holidays.edit_holiday_status_form` |  |
| `views/leave_balance_views.xml` | `hr_leave_mandatory_day_view_list_steelhouse` | `hr.leave.mandatory.day` | extension | `hr_holidays.hr_leave_mandatory_day_view_list` |  |
| `views/leave_balance_views.xml` | `resource_calendar_leaves_tree_inherit_steelhouse` | `resource.calendar.leaves` | extension | `hr_holidays.resource_calendar_leaves_tree_inherit` |  |
| `views/leave_balance_views.xml` | `hr_accrual_level_view_form_steelhouse` | `hr.leave.accrual.level` | extension | `hr_holidays.hr_accrual_level_view_form` |  |
| `views/leave_balance_views.xml` | `hr_accrual_plan_view_tree_steelhouse` | `hr.leave.accrual.plan` | extension | `hr_holidays.hr_accrual_plan_view_tree` |  |
| `views/leave_balance_views.xml` | `hr_accrual_plan_view_form_steelhouse` | `hr.leave.accrual.plan` | extension | `hr_holidays.hr_accrual_plan_view_form` |  |
| `views/leave_balance_views.xml` | `hr_leave_view_kanban_days_steelhouse` | `hr.leave` | extension | `hr_holidays.hr_leave_view_kanban` |  |
| `views/leave_balance_views.xml` | `hr_leave_allocation_view_kanban_days_steelhouse` | `hr.leave.allocation` | extension | `hr_holidays.hr_leave_allocation_view_kanban` |  |
| `views/leave_report_views.xml` | `edit_holiday_status_form_sh_report` | `hr.leave.type` | extension | `hr_holidays.edit_holiday_status_form` |  |
| `views/mandatory_day_views.xml` | `hr_leave_mandatory_day_view_form_sh_monthly` | `hr.leave.mandatory.day` | extension | `hr_holidays.hr_leave_mandatory_day_view_form` |  |
| `views/mandatory_day_views.xml` | `hr_leave_mandatory_day_view_list_sh_monthly` | `hr.leave.mandatory.day` | extension | `hr_holidays.hr_leave_mandatory_day_view_list` |  |
| `views/mandatory_day_views.xml` | `hr_leave_mandatory_day_view_search_sh_monthly` | `hr.leave.mandatory.day` | extension | `hr_holidays.hr_leave_mandatory_day_view_search` |  |
| `views/res_users_views.xml` | `view_users_form_simple_modif_steelhouse` | `res.users` | extension | `mail.view_users_form_simple_modif_mail` |  |
| `views/res_users_views.xml` | `view_users_form_steelhouse` | `res.users` | extension | `mail.view_users_form_mail` |  |
| `views/res_users_views.xml` | `view_users_form_preferences_sh_own_wage` | `res.users` | extension | `hr.res_users_view_form_preferences` | „პირადი“ → group „ხელფასი“, read-only (75, D-46) |
| `views/res_users_views.xml` | `mail_activity_view_tree_steelhouse` | `mail.activity` | extension | `mail.mail_activity_view_tree` |  |

### Module `steelhouse_hr_tasks`

| file | xml id | model | type | inherits | groups |
|---|---|---|---|---|---|
| `views/task_hr_process_views.xml` | `view_project_task_form_sh_hr_process` | `project.task` | extension (HR block, buttons) | `project.view_task_form2` |  |
| `views/task_hr_process_views.xml` | `view_project_task_search_sh_hr_process` | `project.task` | extension | `project.view_task_search_form` |  |
| `views/task_hr_process_views.xml` | `view_project_task_kanban_sh_hr_board`, `view_project_task_list_sh_hr_board` | `project.task` | primary, no create |  |  |
| `views/hr_task_config_views.xml` | `view_steelhouse_hr_task_config_form_sh_hr` | `steelhouse.hr.task.config` | form: one line of tab buttons („ადამიანები“ + one per template from `_get_view` + „+ ახალი შაბლონი“), the template's required fields, sub-tasks, rename / archive / delete buttons |  |  |
| `views/hr_task_config_views.xml` | `view_steelhouse_hr_kind_form_sh_hr` | `steelhouse.hr.kind` | form (name, required fields, sub-tasks) |  |  |
| `views/hr_task_config_views.xml` | `view_steelhouse_hr_field_list_sh_hr`, `view_steelhouse_hr_field_form_sh_hr` | `steelhouse.hr.field` | list (trash button), form (name + type) |  |  |
| `wizard/hr_refuse_wizard_views.xml` | `view_steelhouse_hr_refuse_wizard_form_sh_hr` | `steelhouse.hr.refuse.wizard` | form |  |  |

Actions / menus: `action_sh_hr_board`, `action_sh_hr_new_vacancy` / `_hire` / `_dismissal`, `action_sh_hr_new_kind`, `action_sh_hr_task_config` (server action); app menu „კადრები“ (მოთხოვნები / ახალი მოთხოვნა / პარამეტრები - `hr.group_hr_user`); `menu_sh_hr_new_kind` „+ ახალი შაბლონი“ (`hr.group_hr_user`); the items of the templates HR creates are records made by `steelhouse.hr.kind` (no xml id).
Assets: `static/src/hr_tasks.scss` (red * on required labels, created fields styled like the others), `static/src/hr_field_create.js` (patch of `Many2XAutocomplete`, only for `steelhouse.hr.field`: „+ ახალი ველი“ always offered - D-13), `static/src/hr_kind_menu.js` (patch of `FormController` for `steelhouse.hr.kind` / `steelhouse.hr.task.config`: after a save the top menu and the cached views reload; deleting a template returns to the settings - D-14).

### Module `steelhouse_elearning`

| file | xml id | model | type | inherits |
|---|---|---|---|---|
| `views/slide_channel_views.xml` | `view_slide_channel_form_sh_course` | `slide.channel` | extension: no „Invite“, prerequisites hidden, deadline / reminder, publish switch, „ყდის ფერი“ („ყდის ხატულა“ hidden since 19.0.1.22.0, owner 2026-12-08), „შეტყობინება მონაწილეებს“ | `website_slides.view_slide_channel_form` |
| `views/slide_channel_views.xml` | `view_slide_slide_form_sh_publish` | `slide.slide` | extension: publish switch + time, „პასუხების ჩვენება“, article editor under the title, question list column | `website_slides.view_slide_slide_form` |
| `views/slide_channel_views.xml` | `view_slide_question_form_sh_multiple` | `slide.question` | extension: „რამდენიმე პასუხის არჩევა“ | `website_slides.slide_question_view_form` |
| `views/backend_theme_views.xml` | `slide_channel_view_kanban_sh_look`, `slide_slide_view_kanban_sh_look` | `slide.channel`, `slide.slide` | kanban: top colour bar, icon tile, „გამოქვეყნებულია“ pill; content tile in the course colour | standard kanbans |
| `views/website_slides_templates.xml` | `lesson_content_quiz_question_sh_hide_correct` and the done-button templates | QWeb | no manual done, right answer not in the page, several-answers inputs | `website_slides.*` |
| `views/website_theme_templates.xml` | `sh_course_cover`, `course_card_sh_cover`, `course_main_sh_cover`, `course_slides_list_slide_sh_type`, `course_promoted_slide_sh_cover`, `lesson_card_sh_cover` | QWeb | cover without image, content type tile | `website_slides.*` |
| `views/website_theme_templates.xml` | `course_sidebar_sh_no_share`, `slide_content_detailed_sh_no_share`, `slide_fullscreen_sh_no_share` | QWeb | no „Share“ button (19.0.1.23.0) | `website_slides.course_sidebar`, `slide_content_detailed`, `slide_fullscreen` |
| `wizard/*_views.xml` | invite window (people group), `steelhouse.course.message` form, `view_steelhouse_quiz_import_form` | wizard | | `website_slides.slide_channel_invite_view_form` |

Assets: frontend `quiz_feedback.js` + `quiz_multi.xml` (quiz page / fullscreen), `website_theme.scss` (body `.o_wslides_body` only); embed `pdf_fit_width.js`; backend `elearning_app_class.js` (body class `o_sh_elearning_app` while „კურსების მართვა“ is open) + `backend_theme.scss` (task-app look; wider quiz points fields, 19.0.1.25.0) + `website_no_edit.xml` (`website.WebsiteSystrayItem` extension: „+ ახალი“, „რედაქტირება“, phone preview only for website designers, 19.0.1.24.0). `website_theme.scss` also hides „Add Content“ / „Add Section“ / the article pencil (`enable_editor`) on the course pages (19.0.1.24.0). Course kanban labels Invited / Ongoing / Finished / Total translated in the DB + `i18n/ka/website_slides.po`.

### Module `steelhouse_snow`

No models, views, data or security. Assets: backend `static/src/snow/snow.scss` (`.o_main_navbar::after`, two tiled SVG layers, animation `o_sh_snow_fall`) and `static/src/snow/santa.scss` (19.0.1.2.0 - 6.0: Santa hat `static/img/santa_hat.svg` on the emblem, sleigh `static/img/sleigh.svg` on `.o_main_navbar::before` behind the menu texts, `pointer-events: none`, moved with `transform` only; no stacking context on the bar, so the apps menu of `web_responsive` is not trapped; hidden on narrow screens); frontend `static/src/login/login_snow.scss` (snow drawn over `login_brand.png` on the login page, `static/img/login_snow.svg`) and `login_santa.scss` (hat on the login logo). Drawings from `fmg_new_year` (LGPL-3). Depends on `web` only (D-38).

### Module `steelhouse_theme`

No models, views, data or security; depends on `web`. Assets: scss colour variables (blue, top bar `#235291`), one bundled font (Noto Sans Georgian), company emblem in the top bar, dropdowns / menus as rounded cards (D-41, 19.0.1.0.0).

### Module `steelhouse_project`

| file | xml id | model | type | inherits | groups |
|---|---|---|---|---|---|
| `views/project_task_views.xml` | `view_task_form_steelhouse` | `project.task` | extension | `project.view_task_form2` |  |
| `views/project_task_views.xml` | `view_task_list_steelhouse` | `project.task` | extension | `project.project_task_view_tree_main_base` |  |
| `views/project_task_views.xml` | `view_task_search_steelhouse` | `project.task` | extension | `project.view_task_search_form` |  |
| `wizard/task_extension_wizard_views.xml` | `view_task_extension_wizard_form` | `steelhouse.task.extension.wizard` | form |  |  |
| `wizard/task_reason_wizard_views.xml` | `view_task_reason_wizard_form` | `steelhouse.task.reason.wizard` | form |  |  |

## Security

Groups: no new groups. Used: `base.group_user`, `base.group_system`, `project.group_project_user`, `project.group_project_manager`, `hr_holidays.group_hr_holidays_user`.

Employees app rights (configuration, 2026-12-09): `hr.group_hr_manager` - HR only (1 person), `hr.group_hr_user` - one more person (implied by her time off officer group), the system administrators; removed from every other user and from the groups implied by `base.default_user_group` (new users get none). Others read colleagues through `hr.employee.public` („ცნობარი“) and their own card / profile; wage and private fields - HR only, own wage via `sh_own_wage` (D-46); the page „დეპარტამენტები“ lists every department to every internal user (D-47), the employee's department of a deputy is read with sudo (19.0.1.77.0). Deactivating a user (`res.users`) stays with the administrator.

`ir.model.access.csv`

| module | model | group | r | w | c | d |
|---|---|---|---|---|---|---|
| task_flow | `steelhouse.task.flow.wizard` | `project.group_project_user` | 1 | 1 | 1 | 1 |
| task_flow | `steelhouse.task.template.wizard` | `base.group_user` | 1 | 1 | 1 | 1 |
| task_flow | `steelhouse.task.final.wizard` | `base.group_user` | 1 | 1 | 1 | 1 |
| task_flow | `steelhouse.task.section` | `base.group_user` | 1 | 1 | 1 | 1 |
| task_flow | `sh.task.flow.event` | `base.group_system` | 1 | 1 | 1 | 1 |
| task_flow | `steelhouse.task.responsible.change` | `base.group_user` | 1 | 0 | 0 | 0 |
| task_flow | `steelhouse.task.responsible.change` | `base.group_system` | 1 | 1 | 1 | 1 |
| task_flow | `steelhouse.project.hold.wizard` | `project.group_project_user` | 1 | 1 | 1 | 1 |
| task_flow | `steelhouse.task.step.assignee` | `base.group_user` / `base.group_system` | 1 | 0 / 1 | 0 / 1 | 0 / 1 |
| hr | `steelhouse.leave.delegation` | `base.group_user` | 1 | 1 | 1 | 1 |
| hr | `steelhouse.leave.balance` | `base.group_user` | 1 | 0 | 0 | 0 |
| project | `steelhouse.task.extension.request` | `project.group_project_user` | 1 | 1 | 1 | 0 |
| project | `steelhouse.task.extension.request` | `project.group_project_manager` | 1 | 1 | 1 | 1 |
| project | `steelhouse.task.reason.wizard` | `project.group_project_user` | 1 | 1 | 1 | 1 |
| project | `steelhouse.task.extension.wizard` | `project.group_project_user` | 1 | 1 | 1 | 1 |
| hr_tasks | `steelhouse.hr.task.config` | `base.group_user` / `hr.group_hr_user` | 1 | 0 / 1 | 0 / 1 | 0 |
| hr_tasks | `steelhouse.legal.entity`, `steelhouse.hr.subtask.rule`, `steelhouse.hr.field` | `base.group_user` / `hr.group_hr_user` | 1 | 0 / 1 | 0 / 1 | 0 / 1 |
| hr_tasks | `steelhouse.hr.kind` | `base.group_user` / `hr.group_hr_user` | 1 | 0 / 1 | 0 / 1 | 0 / 1 |
| hr_tasks | `steelhouse.hr.refuse.wizard` | `base.group_user` | 1 | 1 | 1 | 1 |
| elearning | `steelhouse.course.message` | `website_slides.group_website_slides_officer` | 1 | 1 | 1 | 1 |
| elearning | `steelhouse.quiz.import` | `website_slides.group_website_slides_officer` | 1 | 1 | 1 | 1 |
| task_flow | `project.project` (`access_sh_project_project_employee_create`, D-30) | `base.group_user` | 1 | 0 | 1 | 0 |

Record rules

| xml id | model | scope | perms | domain (short) |
|---|---|---|---|---|
| `rule_sh_task_department` | `project.task` | global | read | all for project administrators / `sh_see_all_tasks`; else template, no project, created by me, `sh_job_viewer_ids`, `sh_party_user_ids in user.sh_see_user_all_ids`, department in `user.sh_see_department_all_ids` |
| `rule_sh_task_department_write` | `project.task` | global | write, unlink | all for project administrators; else template, no project, main responsible, performer, reviewer, creator, head of the task's department |
| `rule_sh_project_department` | `project.project` | global | read, write, unlink | all for project administrators / `sh_see_all_tasks`; else template, every department board (`sh_is_department`, D-23, 195), manager, member or head of the department, a job of mine in it, departments given to me |
| `rule_sh_responsible_change` | `steelhouse.task.responsible.change` | global | - | all for project administrators / `sh_see_all_tasks`; else rows I made or that name me, departments given to me or headed by me |
| `rule_leave_balance_own` | `steelhouse.leave.balance` | `base.group_user` | - | `user_id = user` |
| `rule_leave_balance_officer` | `steelhouse.leave.balance` | `hr_holidays.group_hr_holidays_user` | - | all |
| `rule_hr_leave_co_head` | `hr.leave` | `base.group_user` | - | `employee_id.sh_head_user_ids` contains me, validation by manager |
| `rule_hr_leave_allocation_co_head_read` | `hr.leave.allocation` | - | read | `employee_id.sh_head_user_ids` contains me |
| `rule_hr_leave_deputy_read` | `hr.leave` | - | read | I am a deputy in `delegation_ids` |
| `rule_hr_leave_approver` | `hr.leave` | `base.group_user` | read, write | I am in `sh_stage1_user_ids` or in the type's `responsible_ids` (D-16) |
| `rule_hr_leave_allocation_approver_read` | `hr.leave.allocation` | `base.group_user` | read | `employee_id.sh_leave_ids.sh_stage1_user_ids` contains me (D-16) |

## Integrations

- No external systems. Outgoing e-mail is not configured (SMTP pending); notifications go through Odoo Discuss.
- Controllers: `steelhouse_hr/controllers/org_chart.py` (overrides two `hr_org_chart` routes), `controllers/thread.py` (overrides `_get_thread_with_access_for_post`, no route of its own), `steelhouse_task_flow/controllers/app_icon.py` (D-26: inherits `WebManifest._get_webmanifest` / `_icon_path`, routes `/apple-touch-icon.png`, `/apple-touch-icon-precomposed.png`), `steelhouse_elearning/controllers/main.py` (inherits `WebsiteSlides.slide_view`, `slide_quiz_submit`, `_get_slide_quiz_data`).

## Scheduled jobs

| xml id | module | every | method |
|---|---|---|---|
| `ir_cron_sh_repeat` | task_flow | 1 h | `_cron_sh_repeat()` |
| `ir_cron_sh_overdue_notify` | task_flow | 1 h | `_cron_sh_overdue_notify()` |
| `ir_cron_sh_weekly_digest` | task_flow | 1 day | `_cron_sh_weekly_digest()` |
| `ir_cron_sh_place_personal` | task_flow | 1 day | `_cron_sh_place_personal()` |
| `cron_sync_leave_approvals` | hr | 1 h | `_sh_sync_approval_activities()` |
| `cron_quarter_allocations` | hr | 1 day | `_sh_sync_quarter_allocations()` |
| `cron_mandatory_days_monthly` | hr | 1 day | `_sh_generate_monthly()` |
| `ir_cron_sh_slide_publish` | elearning | 15 min | `_sh_cron_publish_scheduled()` |
| `ir_cron_sh_course_deadline` | elearning | 1 day | `_sh_cron_deadline_reminder()` |
| `ir_cron_deadline_notifications` | project (not installed) | - | - |

Server cron (outside Odoo): `/etc/cron.d/steelhouse-backup` - backup 02:00 daily, restore test on the 2nd of each month 03:30 (`deploy/backup/`).

## Migration / data

| module | version | script | what |
|---|---|---|---|
| task_flow | 19.0.1.13.0 | `pre-migrate.py` | see the script |
| task_flow | 19.0.1.56.0 - 58.0 | `post-migrate.py` | see the scripts |
| task_flow | 19.0.1.144.0 | `post-migrate.py` | see the script |
| task_flow | 19.0.1.176.0 | `post-migrate.py` | extra viewers of the old confidential tasks carried over to `sh_extra_viewer_ids` |
| task_flow | 19.0.1.177.0 | - | new column `sh_start_request_date`, empty on existing tasks |
| task_flow | 19.0.1.180.0 | `post-migrate.py` | tasks in a „მიღებული“ stage moved to „მიმდინარე“, the emptied stages archived; `sh_work_start` filled from the first acceptance |
| task_flow | 19.0.1.181.0 - 183.0 | - | new table `steelhouse_task_responsible_change` (+ `reason`, `kind`); earlier changes are not in it |
| task_flow | 19.0.1.186.0 | - | `sh_main_task_id`, `sh_step_foreign` computed for every task on upgrade |
| task_flow | 19.0.1.201.0 | `post-migrate.py` | open main tasks get the people of their open steps (`_sh_step_sync('backfill')`, D-27) |
| task_flow | 19.0.1.209.0 | - | new columns `sh_start_request_user_id`, `sh_start_request_state`, `sh_start_decision_user_id`, `sh_start_decision_date`, `sh_start_refuse_reason` - empty on existing tasks (an old request without a state does not wait for anybody) |
| task_flow | 19.0.1.217.0 | `post-migrate.py` | department boards still on the default task label get „დავალებები“ |
| task_flow | 19.0.1.224.0 | `post-migrate.py` | tasks already resumed (last hold event = resume, not on hold) get `sh_resumed` (D-44) |
| task_flow | 19.0.1.227.0 | `post-migrate.py` | personal column „შეჩერებული“ for every user, held tasks moved there (D-45) |
| hr | 19.0.1.38.0, 46.0, 54.0 | `post-migrate.py` | see the scripts |
| hr | 19.0.1.66.0 | `post-migrate.py` | `_sh_store_approvers()` on every existing time off request |
| hr_tasks | 19.0.1.10.0, 11.0, 15.0 | `post-migrate.py` | `_sh_defaults()` (kinds, field records, default required lists and sub-task rules); `sh_hr_kind_id` recomputed |
| hr_tasks | 19.0.1.14.0 | `pre-migrate.py` | lawyer / accountant sub-task rules converted to chosen people |
| hr_tasks | 19.0.1.22.0 | `pre-migrate.py`, `post-migrate.py` | `kind_id` filled on fields and sub-task rules by SQL; required fields copied from the old `sh_hrt_cfg_reqf_<kind>_rel` tables (kept, unused) to the template; built-in templates get order 1-3, settings and their XML menu items |

One-off data scripts: `deploy/setup_*.py` (Odoo shell); `deploy/setup_finance_analytics_tasks.py` (48 questionnaire tasks, saved 2026-11-28); `deploy/move_steps_to_responsible_department.py` (74 open steps moved 2026-11-30, undo list on the server in `/var/backups/odoo/`); `deploy/hide_unused_menus.py` (+ the apps To-do, Contacts, Apps); `deploy/assign_sales_control.py` (a daily „SAL-0022“ control task per sales team member, 2026-12-04); `deploy/revert_step_assignees.py` (undo of D-27 for chosen tasks or a department); `deploy/setup_contact_creation.py` (internal users imply the standard „Contact Creation“ right, 2026-12-03); `deploy/setup_elearning.py` (D-29, 2026-12-07: website homepage `/odoo`, `website.login_layout` off, time off officers imply the eLearning officer group, menu „სასწავლო კურსები“, two courses with the manuals as PDF). The client's visibility list: `deploy/setup_task_visibility.py`.

## Tests

No automated tests (D-8). Each change is checked by hand on the live server, in the demo department "სადემონსტრაციო განყოფილება" with users `demo.manager` / `demo.employee` / `demo.employee2`.
The recording scripts in `deploy/manual_video/` act as scripted checks of the flows below (they stop with an error when a step does not behave as written):

| AC | script | what it asserts |
|---|---|---|
| AC-1, AC-2, AC-3, AC-11 | `v1_employee.py` | accept -> `accepted`, stage bar -> `in_progress`, done -> `review`, hold with a reason -> `on_hold` (stage read back over RPC) |
| AC-3, AC-4 | `v3_reviewer.py` + `v3_play.py` | approve -> `done`, reject with a reason -> `returned`, resume -> `new`, cancel -> `cancelled` |
| AC-6, AC-7, AC-8, AC-9 | `v4_sequence.py` | step dragged into another step lands in that column; `depend_on_ids` equal the planned ones (`tidy`) |
| AC-10, AC-12 | `v4_sequence.py` | `sh_start_request_date` set after the request; `sh_continue_ok` set after "შემდეგის დაშვება"; next step accepted |
| AC-5, AC-13, AC-14, AC-15, AC-16 | - | not covered by a script |

## Traceability

| AC | models / fields | check |
|---|---|---|
| AC-1 | `project.task` personal stages, `task_personal.py` | `v1_employee.py` |
| AC-2, AC-3 | `project.task.type.sh_kind`, `action_sh_accept`, `action_sh_mark_done` | `v1_employee.py` |
| AC-4, AC-5 | `reviewer_ids`, `return_reason`, `sh_approval_reject` | `v3_play.py` (AC-5: none) |
| AC-6, AC-7 | `depend_on_ids`, `_sh_check_not_waiting`, `_sh_open_before_review` | `v4_sequence.py` |
| AC-8 | `sh_parallel_ids`, `sh_chain_move` | `v4_sequence.py` |
| AC-9 | `sh_card_list('chain')`, `sh_step_badge` | `v4_sequence.py` |
| AC-10, AC-11 | `sh_continue_ok`, `sh_prev_held`, `action_sh_allow_next`, `task_hold.py` | `v4_sequence.py`, `v1_employee.py` |
| AC-12 | `sh_start_request_date`, `sh_start_request_state`, `sh_can_request_start`, `action_sh_request_start`, `sh_start_allow`, `sh_start_refuse` (B-12, B-44) | `v4_sequence.py` (the request only; the decision is not recorded in a video yet) |
| AC-13, AC-14 | `sh_party_user_ids`, `sh_job_viewer_ids`, `res.users.sh_see_*`, `rule_sh_task_department*` | none |
| AC-15 | `task_reports.py`, `task_pdf.py` | none |
| AC-16 | `hr.leave`, `sh_stage1_user_ids`, `steelhouse.leave.delegation`, `leave_approval_flow.py`, `security/leave_co_head_rules.xml` | shell test with rollback (2026-11-27) |
| AC-17 | `deploy/manual_video/` | frames checked by hand |
| - (no AC yet) | `steelhouse_hr_tasks` | shell scripts with rollback + screenshots, by hand |
| - (no AC yet) | `steelhouse_elearning` (D-33, D-34) | shell tests with rollback, owner / HR in the browser |
| - (no AC yet) | `res.users.sh_own_wage` (D-46) | shell test with rollback 2026-12-12 (own wage seen, a colleague's empty, HR sees all) |
| - (no AC yet) | `hr.department._search_has_read_access` (D-47) | shell test with rollback 2026-12-15 (two non-HR users: 50 of 50 departments, no write); screenshot as a demo employee |
| AC-16 | deputy pick with sudo department reads (77) | shell test with rollback 2026-12-15 (non-HR user: pick deputy, change department, prefill, time off saved -> confirm) |

## Open questions
1. Standard-first rows marked "not recorded": the reason for custom code was not written down at the time.
2. Migration scripts before 176 are listed without a description - read the script before relying on it.
3. `sh.task.flow.event` and `steelhouse.task.section` do not follow the same model prefix.
4. `steelhouse_hr_tasks` has no acceptance criterion in `Docs/PRD.md` (see PRD open questions).
5. B-32 - B-43 (chat progress, change of the responsible / assignees with a reason, department follows the responsible, „მთავარი დავალებები“, the user's own step on the card and in the sequence, locked step switch, reviewer's own confirmation) have no acceptance criterion in `Docs/PRD.md`.
6. 19.0.1.186.0 - 194.0 were deployed on 2026-12-01 / 02 and checked by server-side reads and by the live JS / CSS bundles; in a browser only the task form (repeat fields) and „ჩემი დავალებები“ were looked at (test account) - the rest waits for a look as demo users.
7. `_sh_home_project_ids` (190) and `_sh_home_project` answer the same question in two places - the single-user one could call the batch one.
8. 195 - 196 (D-23, D-24) are in git (5265772); whether they are on the server was not checked on 2026-12-03 (no VPN). 2026-12-06: the server has `steelhouse_task_flow` 19.0.1.201.0, so they are installed.
10. `steelhouse_hr` 71 (D-28, list cut) was checked on the server by a shell call and the Excel export; the page and the PDF were not looked at in a browser; no pending request existed to see „⏳ ელოდება“.
11. eLearning (D-29) was checked on the server by the setup script output, the login page and `/` (headless browser), both JS bundles (`node --check`); „სასწავლო კურსები“ was not opened as an employee or as HR (no password). Regression check after the install (2026-12-07, Odoo shell as an employee and as HR, rolled back): home page, approvals, board read, sequence data, deadline report, own time off, „ჩემთან დასამტკიცებელი“, a new time off request (-> confirm) and a new task (-> „ახალი“) - all OK; `/`, `/odoo`, `/web/login` on the domain and the IP reach the login (an English browser gets the website prefix `/en/`); manifest and iPhone icon still the company's (D-26).
12. `steelhouse_elearning` (D-33, D-34) has no acceptance criterion in `Docs/PRD.md`; the look (19.0.1.18.0 - 21.0) was checked by server-side renders and bundles only - not seen in a browser by us (no test session).
9. D-23 adds the leaf to a rule that also covers write / unlink - check on the server that a plain user still cannot edit another department's board (the access rights of `project.project`).

## Drift log
- 2026-12-15: since HR rights were limited (2026-12-09) a non-HR employee got an access error on `version_id` when picking a deputy, and „დეპარტამენტები“ in Employees showed only managed departments; fixed in `steelhouse_hr` 76 - 77 (D-47) - rows added. `steelhouse_snow` 2 - 6 (Santa hat, sleigh, a teammate's commits) were missing - added.
- 2026-12-12: B-10 / data model had no stage memory for a resume and no column `hold`; since 224 - 227 (D-44, D-45) a resume goes back to `sh_pre_hold_stage_id` and `sh_phase` has `hold` - rows added.
- 2026-12-12: Security said nothing of the Employees app groups; until 2026-12-09 every user had `hr.group_hr_user` / `hr_manager` by default, since then only HR - section updated.
- 2026-12-09: the new occurrence of a repeating task carried the original's deadline shifted to the new start (last day of the month kept for monthly tasks); since 19.0.1.210.0 the occurrence, its sub-tasks and its sequence steps are created with an empty deadline, set by hand (owner's request; `_sh_repeat_deadline` removed).
- 2026-12-09: B-12 said the start request notifies the people of every open previous task and changes nothing; since 19.0.1.209.0 (D-39) it waits for the main responsible in „დადასტურებები“ and „დაშვება“ opens the lock - B-12 corrected, B-44 and the new fields added; module `steelhouse_snow` (19.0.1.1.0, D-38) was missing - added; the app icon files (`static/img/app_icon/*.png`, D-26) now hold the snow-covered logo.
- 2026-12-08: B-3 said „✔ შესრულებულია“ always moves a task to `review`; since 19.0.1.208.0 a doer who is also a reviewer lands in `done` (B-43) - corrected. `steelhouse_task_flow` 207 - 208 (`check_locked`, `task_self_review.py`) added.
- 2026-12-08 (2): `steelhouse_task_flow` 207 - 208 (a teammate's commits: locked step switch, `models/task_self_review.py`, D-36) were missing - added as B-42, B-43; `steelhouse_elearning` 26 - 27 (D-37) were documented with the code; ARCHITECTURE said 32 `project.task` classes - there are 39 files (corrected).
- 2026-12-08: `steelhouse_task_flow` 206 (board „განმეორებადი“ grouped by `sh_phase`, a teammate's commit) was missing - added; `steelhouse_hr` 72 (D-35) and `steelhouse_elearning` 22 - 25 added.
- 2026-12-07: `steelhouse_elearning` (whole module, 19.0.1.0.0 - 21.0) and `steelhouse_task_flow` 202 - 205 (D-30 - D-32: `name_create`, create row on `project.project`, `task_step_wait.py`, step sheet view) were missing - added.
- 2026-12-06: `steelhouse_task_flow` 197 - 201 (D-25 - D-27: `task_one_assignee.py`, `steelhouse.task.step.assignee`, `controllers/app_icon.py`, migration 201, three deploy scripts) and `steelhouse_hr.sh_leave_approval_path` (70) were missing - added.
- 2026-12-03: `hr.employee.sh_leave_approver_ids` (`steelhouse_hr` 69, D-22) was missing from the data model - added; a teammate's commit 8f58370 had used the number D-22, so the task_flow decisions of 195 / 196 are D-23 / D-24.
- 2026-12-02: the row of `action_sh_all_tasks` and B-37 said the page shows the viewer's own steps and the steps of another department; since 19.0.1.189.0 it shows main tasks only (D-20) - corrected. B-32 described the old long chat message - corrected (193).
- 2026-11-30: B-2 said accepting moves a task to `accepted`; since 19.0.1.180.0 the code moves it to `in_progress` - corrected.
