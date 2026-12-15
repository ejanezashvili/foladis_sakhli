<!-- last-synced: 2026-12-15, commit: 836607c -->
# Architecture

## Components

| Component | Where | Responsibility |
|---|---|---|
| Odoo 19.0 Community | server, service `odoo` | `project`, `hr`, `hr_holidays`, `mail` (Discuss) - the base everything extends |
| `steelhouse_hr` | `addons/steelhouse_hr` | structure: several equal heads, org chart, hierarchy views; time off: delegations, approval order, balance per quarter, report |
| `steelhouse_task_flow` | `addons/steelhouse_task_flow` | task life cycle, review, sequences of steps, hold / resume, visibility, boards, home page, approvals app, reports, notifications |
| `steelhouse_hr_tasks` | `addons/steelhouse_hr_tasks` | HR processes (vacancy, hiring, dismissal + templates HR creates, each a menu item made by the module) as tasks on the board „კადრები“: required fields, fields HR creates, director approval, sub-tasks (D-10 - D-14) |
| `steelhouse_project` | `addons/steelhouse_project` | earlier task module (stages, deadline extension requests) - not installed |
| OCA `auditlog` | `addons/oca/auditlog` | audit log of tasks, projects, users (rules loaded by `deploy/setup_auditlog.py`) |
| OCA `web_responsive` | `addons/oca/web_responsive` | apps home screen, mobile layout |
| eLearning (standard `website_slides` + `website`) | server, configured by `deploy/setup_elearning.py` | knowledge base: courses with the manuals (PDF), videos by link, internal rules (D-29); homepage `/odoo`, `website.login_layout` off, app „ვებსაიტი“ developer mode only |
| `steelhouse_elearning` | `addons/steelhouse_elearning` | courses: invite by department / everyone, publish switch and time, course deadline + reminder, completion by the system only, quiz feedback and several-answers questions (D-33); website look and course covers, backend in the task-app look (D-34) |
| `steelhouse_snow` | `addons/steelhouse_snow` | winter look: snowflakes falling over the top bar in every app, snow on the login logo - CSS + SVG only, no models (D-38) |
| `steelhouse_theme` | `addons/steelhouse_theme` | one look in every app: blue colour variables of Odoo, one bundled font, emblem in the top bar, dropdowns as rounded cards - scss only, depends on `web` (D-41) |
| Georgian translation | `i18n/ka/*.po` | standard modules' interface in Georgian (`deploy/apply_ka_translations.sh`) |
| Setup scripts | `deploy/setup_*.py` | one-off data: structure, automation rules, task properties, visibility list (Odoo shell) |
| Backup | `deploy/backup/` | nightly dump + filestore, monthly restore test (server cron) |
| HTTPS (prepared, off) | `deploy/https/` | nginx config + steps, switched on once there is a domain |
| Video manuals | `deploy/manual_video/` | playwright drives the live UI as demo users, ffmpeg writes mp4 |

## Data flow

```mermaid
flowchart LR
    U[Users - browser] -->|HTTP| O[Odoo 19 web client]
    O --> TF[steelhouse_task_flow]
    O --> HR[steelhouse_hr]
    TF -->|_inherit project.task / project.project| P[(project)]
    TF -->|departments, heads| HR
    O --> HT[steelhouse_hr_tasks]
    O --> EL[steelhouse_elearning]
    O -->|CSS over .o_main_navbar, login page| SN[steelhouse_snow]
    O -->|scss variables of web| TH[steelhouse_theme]
    EL -->|_inherit slide.channel / slide.slide / slide.question, controller WebsiteSlides| WS[(website_slides)]
    EL -->|departments, employees| HR
    C --> EL
    HT -->|_inherit project.task, stage kinds, visibility| TF
    HR -->|_inherit hr.department / hr.employee / hr.leave| H[(hr, hr_holidays)]
    TF -->|message_post, notifications| M[(mail / Discuss)]
    HR -->|activities, notifications| M
    A[OCA auditlog] -->|logs writes| P
    C[Odoo cron] --> TF
    C --> HR
    P --- DB[(PostgreSQL: steelhouse)]
    H --- DB
    B[server cron 02:00] -->|pg_dump + filestore| BK[/var/backups/odoo/]
    DB --> B
    V[deploy/manual_video - playwright] -->|browser + JSON-RPC as demo users| O
    S[deploy/setup_*.py - Odoo shell] --> DB
```

| From | To | What | How |
|---|---|---|---|
| Web client (OWL widgets) | `project.task` | sequence tab, card lists, approvals, dashboard, reports | `orm.call` on model methods (`sh_chain_*`, `sh_card_list`, `sh_approval_*`) - no custom HTTP routes |
| `steelhouse_task_flow` | `steelhouse_hr` | department heads for write rights and escalation | `hr.department.sh_all_manager_user_ids` |
| Task changes | people | notifications | `message_post` with `partner_ids` (Discuss inbox); no e-mail (SMTP pending) |
| Odoo cron | tasks, time off, courses | repeat, overdue, digest, personal columns, deputies, allocations, mandatory days; scheduled publishing, course deadline reminder | 9 `ir.cron` records (see SPEC) |
| Server | backup folder | database + filestore | `/usr/local/bin/steelhouse_backup.sh` |

No external systems are integrated.

## Extension points

| Core model | Extended in | What for |
|---|---|---|
| `project.task` | 41 files in `steelhouse_task_flow/models/` (one topic per file) | stages, review, sequences, hold, visibility, cards, reports |
| `project.task.type`, `project.task.stage.personal` | `project_task_type.py`, `task_personal_hold.py` | `sh_kind` - the meaning of a stage; personal column „შეჩერებული“ (D-45) |
| `project.project` | `project_project.py`, `task_hold.py`, `task_view_departments.py`, `project_department_page.py` | department boards, project hold, page „დეპარტამენტები“ limited to own departments (D-43) |
| `res.users` | `task_visibility.py`, `steelhouse_hr/models/user_own_wage.py` | `sh_see_*` - whose tasks a user sees; own wage in the profile (D-46) |
| `hr.department`, `hr.employee`, `hr.employee.public`, `hr.job` | `steelhouse_hr/models/` | several heads, structure manager, org chart; Employees → Departments open to every internal user (`department_page.py`, D-47) |
| `hr.leave`, `hr.leave.allocation`, `hr.leave.type`, `hr.leave.mandatory.day` | `steelhouse_hr/models/` | approval order, delegations, balance, mandatory days |
| `mail.activity`, `mail.thread`, `mail.notification` | `steelhouse_hr/models/` | approval activities, notification channel |
| `ir.attachment` | `steelhouse_task_flow/models/task_log.py` | task log of attached / removed files |
| `slide.channel`, `slide.slide`, `slide.question`, `slide.channel.invite` | `steelhouse_elearning/models/`, `wizard/` | deadline, cover, publish time, quiz feedback, several answers, invite by department, quiz from a Word file (`steelhouse.quiz.import`, D-37) |

Overridden entry points:
- `project.task.write` - stage rules, sequence lock, resume to "new", review checks (several files, chained by `super()`).
- `project.task.web_search_read` / `web_read_group` - steps hidden from boards (`task_card_lists.py`), except the steps of another department than their main task (`task_department.py`, D-18); the page „მთავარი დავალებები“ (`action_sh_all_tasks`) asks for main tasks only (D-20).
- `project.task.web_save` - the edit lock (`task_edit_lock.py`); a change of the main responsible / assignees needs a reason and the new responsible is written as superuser (`task_handover.py`, D-17).
- JS: field widget `sh_responsible` and a patch of `FormController.onWillSaveRecord` (reason dialog, `static/src/task_handover/`); the step form of `sh_task_chain` fills the department from the chosen responsible; `sh_task_chain` draws the viewer's own steps (`mine` from `sh_chain_data`) bold, opens scrolled to them and opens them as tasks (D-20); `sh_card_lists` lists every item (D-19).
- `WebsiteSlides.slide_view` / `slide_quiz_submit` / `_get_slide_quiz_data` (`steelhouse_elearning/controllers/main.py`) - completion by the system, video in the fullscreen player, several-answers check, hidden quiz feedback. JS: `Quiz.include` (quiz page), `PDFSlidesViewer.getScaleToFit` (fit width), service `sh_elearning_app_class` (body class while the courses app is open); template extension of `website.WebsiteSystrayItem` (website top bar: no „+ ახალი“ / „რედაქტირება“ for non-designers, `static/src/website_no_edit/`).
- `project.task._compute_state`, `is_blocked_by_dependences` - main task never waits; permission to start after a held step.
- `hr_org_chart` controller routes - `steelhouse_hr/controllers/org_chart.py`.
- `web` `WebManifest` (manifest icons, offline page picture) + `/apple-touch-icon.png` - `steelhouse_task_flow/controllers/app_icon.py`; `web.layout` / `web.webclient_bootstrap` icon links - `views/app_icon_templates.xml` (D-26).
- `project.task.write` / `create` / `unlink` also keep the people of open steps on the main task (`task_step_assignees.py`, D-27); `user_ids` of a sub-task / step limited to one (`task_one_assignee.py`, D-25); JS widget `sh_assignees` marks them „⛓“ and warns before removing (`static/src/task_handover/`).
- `project.task.write` (a task entering „შემოწმებაზე“), `sh_chain_toggle_done` and `_sh_ap_notify` are extended once more in `task_self_review.py` (D-36): a task sent to review by one of its own reviewers goes on to „დასრულებული“ in the same call.
- Global record rules on `project.task` and `project.project` - `security/project_rules.xml`.

New models: `steelhouse.task.responsible.change` (log + report, D-17), `steelhouse.task.step.assignee` (D-27), `steelhouse.task.section`, `sh.task.flow.event`, wizards (`steelhouse.task.flow.wizard`, `steelhouse.task.final.wizard`, `steelhouse.task.template.wizard`, `steelhouse.project.hold.wizard`), `steelhouse.leave.delegation`, `steelhouse.leave.balance`, `sh.leave.report`, `steelhouse.course.message`, `steelhouse.quiz.import` (D-37).
