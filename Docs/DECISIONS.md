<!-- last-synced: 2026-12-12, commit: ebd2764 -->
# Decisions

Entries D-1 … D-5 are inferred from the code and `README.md` / `Docs/გეგმა.md`; where the reasoning was not written down at the time it says "not recorded" instead of a guess.

### D-1: Built-in first, then OCA, then custom code
- Date: 2026-11-02 (first commit; `README.md`, `Docs/გეგმა.md`)
- Context: task management for 50–100 users on an existing Odoo 19.0 Community server.
- Decision: use Odoo's own features first, an OCA module second (`auditlog`, `web_responsive`), custom code last.
- Alternatives rejected: a separate system; Odoo Enterprise / Studio - not recorded why.
- Consequences: the requirements map in `Docs/გეგმა.md` marks every requirement N / C / O / X.

### D-2: A stage has a fixed meaning (`sh_kind`)
- Date: 2026-11-05 (first commit of `models/project_task_type.py`)
- Context: stages are per project in Odoo and carry no meaning; the flow (accept, review, return, hold, cancel) must be the same in every department.
- Decision: `project.task.type.sh_kind` (new, accepted, in_progress, on_hold, review, returned, done, cancelled); state follows the stage; reasons are asked in a wizard; only the reviewer or an administrator finishes, returns, cancels.
- Alternatives rejected: not recorded.
- Consequences: every rule in the module reads `sh_kind`, never a stage name or id.

### D-3: Sequences are built on Odoo's task dependencies
- Date: 2026-11-12 (first commit of `models/task_chain.py`)
- Context: a job goes through several departments one after another; some steps run at the same time.
- Decision: use the standard `depend_on_ids` / `dependent_ids`; add the step diagram, the stage lock, the "same step" link `sh_parallel_ids`, and treat the last task as the main task (never waiting, closed only after its steps).
- Alternatives rejected: a new "step" model - not recorded why; sub-tasks are kept for a different purpose (parts of one task).
- Consequences: standard dependency screens still work; steps are hidden from boards by `web_search_read` / `web_read_group` overrides.

### D-4: Visibility by a list, confidentiality removed
- Date: 2026-11-24 (19.0.1.176.0, commit `b274364`)
- Context: the client sent a list of who must see whose tasks (Excel, 2026-11-24); being in a department must no longer show its tasks.
- Decision: global record rules + stored `sh_party_user_ids` (the whole job to its participants) + `res.users.sh_see_*` set on "პროექტი → კონფიგურაცია → დავალებების ხილვა"; the confidential flag, role and board were deleted; "დამატებით ხედავენ" stays per task.
- Alternatives rejected: keeping the confidential role and board (teammates' 159–166). Standard project privacy / followers - **not recorded whether it was checked** (PLAN, Milestone 0).
- Consequences: a department head no longer sees the department's tasks automatically; 314 of 570 tasks that were confidential became visible by the normal rules.

### D-5: Several equal heads of a department
- Date: 2026-11-04 (first commit of `steelhouse_hr/models/hr_department.py`)
- Context: units in the company chart have more than one head with equal rights.
- Decision: `hr.department.manager_ids`; time off is approved first by the head(s) of the unit right under the company, then by the company heads; deputies take over approvals while a head is away.
- Alternatives rejected: the single standard `manager_id` - does not hold several people.
- Consequences: `sh_all_manager_user_ids` is used by the task write rule and by escalation.

### D-6: "დაწყების მოთხოვნა" only notifies; permission stays tied to a held step
- Date: 2026-11-25 (19.0.1.177.0–178.0, commits `d1d3e8d`, `c56cf43`)
- Context: the owner asked how a waiting step can ask to start, and how the previous one can open it. The system had only "▶ შემდეგის დაშვება", shown when the previous step is on hold.
- Decision: a button on the waiting step (form and card) that sends a notification to the people of every open previous task; at most once an hour; not on a main task. The rule itself is unchanged. Confirmed by the owner ("გააკეთე"; later "მთავარია რეალური იყოს" - no further additions).
- Alternatives rejected: letting the previous step's people allow the next one without putting their task on hold; buttons inside the sequence tab and the main task's card list - both offered, not taken.
- Consequences: when the previous step is "in progress", its people must put it on hold before they can allow the next one, or the author moves the step. Standard alternative (activity / @mention) - **not recorded as checked** (PLAN, Milestone 0).

### D-7: One live server, no local or staging instance
- Date: 2026-11-25 (owner's answer)
- Context: three people deploy to the same server; there is no second environment, and the server has one database without dbfilter.
- Decision: changes are checked on the live server, in the demo department with demo users; never a second database on the server. Every upgrade: database dump first, old module files kept, files put back when the upgrade log is not clean.
- Alternatives rejected: a local or staging Odoo - not planned at this stage.
- Consequences: a faulty change is seen by real users until fixed (19.0.1.177.0 showed the request button on main tasks; fixed in 178.0 the same day).

### D-8: No automated tests at this stage
- Date: 2026-11-25 (owner's answer)
- Context: no `tests/` in any module.
- Decision: not planned now. The recording scripts in `deploy/manual_video/` double as scripted checks of the main flows.
- Alternatives rejected: Odoo `TransactionCase` tests - would need an instance to run them on (D-7).
- Consequences: rules outside the recorded flows (visibility, reports, time off) are checked by hand only.

### D-9: Video manuals recorded from scripts on the live system
- Date: 2026-11-24 (owner chose the topics and "create test data, then delete")
- Context: users need manuals that show the real screens; the screens change with almost every version.
- Decision: playwright scripts drive the live UI as three demo users in a demo department; captions and a role chip are drawn into the page; ffmpeg writes mp4 (10–12 MB each).
- Alternatives rejected: recording by hand - has to be redone by hand after every change.
- Consequences: the demo department and users stay on the live server until `cleanup_demo.py` is run; the mp4 files are not in git.

### D-10: HR processes (vacancy, hiring, dismissal) as tasks in a module of their own
- Date: 2026-11-25 (owner chose option „დ“, people selectable in settings)
- Context: the client sent three processes: required fields, HR check, director's approval / refusal, then the
  legal entity's accountant and lawyer join and sub-tasks are made.
- Standard checked: `hr_recruitment` (vacancy and applicants - no director approval step, no required fields per
  request); employee onboarding / offboarding activity plans (no approval, no required data, activities only);
  the Approvals app - Enterprise only; task templates of `project` / `task_flow` (no required fields, no
  director-only step). None of them gives „required data + director approves or refuses + sub-tasks to the
  legal entity's people“ in one place.
- Decision: a new module `steelhouse_hr_tasks` on top of `steelhouse_task_flow`: one board „კადრები“ with its own
  columns (each mapped to an existing stage kind), fields per process kind, a required-field check, director-only
  approve / refuse buttons, sub-tasks on approval; people and legal entities in settings.
- Alternatives rejected: templates only (option „ა“ - required fields not checked); standard HR apps (option „გ“ -
  no approval in Community, process split over three apps).
- Consequences: personal data (ID number, bank account, salary) is kept on the task; only the job's people see it
  (task visibility, D-4). `steelhouse_task_flow` is not edited - its stage kinds, reason windows and visibility are
  relied on and must not change without telling.

### D-11: Fields HR creates himself are Odoo properties, defined per process by the module
- Date: 2026-11-26 (owner: „საჭიროების შემთხვევაში სავალდებულო ველი ... მინდა ახალი შევქმნა“)
- Context: HR must add a field to a process (name, type) and make it required, without a developer.
- Standard checked: Studio - not used (CLAUDE.md rule); a selection over `ir.model.fields` - HR cannot read that
  model (access error in the settings); project task properties - kept per project, every user can change the
  definition, no "required".
- Decision: own model `steelhouse.hr.field` (one list per process: built-in fields + created ones, the required ones
  ticked); `steelhouse.hr.kind.properties_definition` is rebuilt by the module from it; the request shows
  `sh_hr_properties`. "Required" is checked by the request's constraint (properties have no required flag).
- Consequences: deleting a created field hides its values on old requests too; a yes / no field cannot be required.

### D-12: An HR request is created via sudo with fixed department and people
- Date: 2026-11-25 (found in testing: a department head got an access error; the form defaults put the author's
  department and the author as assignee, so that department saw the personal data)
- Decision: `create` of an HR request runs as sudo, sets the board „კადრები“ as the only department, HR managers as
  assignees / reviewers, author + director as extra viewers; the author is kept in `sh_hr_author_id`.
- Consequences: the creating user does not need rights on the HR board; who sees the request is decided only here
  and by task_flow's visibility (D-4).

### D-13: „+ ახალი ველი“ always shown in the required-fields list (front-end patch)
- Date: 2026-11-26 (owner asked for it above „მეტის ძიება...“)
- Context: Odoo's many2many tags offer „შექმნა“ only after text is typed.
- Decision: `static/src/hr_field_create.js` patches `Many2XAutocomplete` (`addCreateEditSuggestion`,
  `buildCreateEditSuggestion`) only when the model is `steelhouse.hr.field`; every other field keeps the standard.
- Consequences: an Odoo upgrade that renames these methods breaks only this item (check after upgrades).

### D-14: HR creates request templates himself (one model for the built-in and the new templates)
- Date: 2026-11-27 (owner: „თუ საჭირო გახდა კადრებმა ახალი შაბლონის შექმნაც რომ შეძლოს. იყოს + ახალი მოთხოვნა“;
  plan confirmed: „დაიწყე“)
- Context: the three processes (vacancy / hire / dismissal) were a fixed selection with one settings tab each and
  fixed menu items, so HR could not add a fourth one.
- Standard checked: project task templates (`is_template`, „New from template“) - they copy a task only: no director
  approval, no required fields, no sub-tasks after the approval, no menu item; Studio - not used (CLAUDE.md rule).
- Decision: the existing `steelhouse.hr.kind` becomes the template (name, order, active, required fields, sub-tasks,
  menu item + window action made by the module, `kind` code `k<id>` for a new one); `project.task.sh_hr_kind` takes
  its choices from it (`_sh_hr_kind_selection`); `steelhouse.hr.field` / `steelhouse.hr.subtask.rule` point to it
  (`kind_id`, `kind` kept as a stored related code). Menu „ახალი მოთხოვნა → + ახალი შაბლონი“ (HR officers). The
  settings keep one line of tabs („ადამიანები“ + one tab per template, built in `_get_view`, owner 2026-11-27: „როგორც
  იყო ისევ ისე“); a tab is an object button (saves the form, sets `config.kind_id`), the page edits the template
  through related fields. A front-end patch (`hr_kind_menu.js`) reloads the top menu and the cached views after a save. Data moved by `migrations/19.0.1.22.0`.
- Consequences: a new template has only the fields HR creates (properties) and the same flow (HR -> director ->
  sub-tasks; „გადახდაში“ stays vacancy only). A template with requests is not deleted, only archived (menu hidden).
  The built-in menu items stay in XML: an upgrade resets their name to the XML one if HR renamed a built-in template.
- Later the same day (19.0.1.26.0-27.0): deleting from the ⚙ menu of the template form was not found by the owner -
  „დაარქივება“ / „შაბლონის წაშლა“ buttons on the template's tab (the page reloads); `hr_kind_menu.js` also patches the
  form's delete confirmation for `steelhouse.hr.kind` (back to the settings, menu + views reloaded).

### D-15: Time off create flushes before OCA auditlog reads the new record
- Date: 2026-11-27 (every new time off / allocation request failed since 2026-11-24 with a database error)
- Context: OCA `auditlog` (D-1) wraps `create` and reads all stored fields of the new record in a throw-away cache;
  the approval activity created in the same call still had pending values, so the read failed and nothing was saved.
- Standard checked: an `auditlog` setting to skip these models - would lose the 8.4 log of time off; changing OCA code -
  not allowed (CLAUDE.md).
- Decision: `steelhouse_hr/models/leave_auditlog_flush.py` - `create` of `hr.leave` and `hr.leave.allocation` ends with
  `self.env.flush_all()` (auditlog wraps the whole chain, so the flush runs before its read).
- Consequences: one extra flush per request; re-check after an `auditlog` update.

### D-16: The first approvers of a time off request are stored on it and may open it
- Date: 2026-11-27 (owner: „ვინც ადასტურებს იმას უნდა ქონდეს ეგ უფლება“ - a unit head could approve but not open
  the request)
- Context: the first approver comes from `_sh_unit_heads` / the card approver (D-5, B-20), not from `leave_manager_id`
  alone, so the standard `hr_holidays` rules did not let him read it or the employee's allocations (balance check).
- Standard checked: `hr_holidays` rules for officers and the card's approver - give either every request (officer) or
  only `leave_manager_id`.
- Decision: `hr.leave.sh_stage1_user_ids` filled by `_sh_store_approvers` (only added, never removed);
  `rule_hr_leave_approver` (read / approve when first approver or a responsible of the type),
  `rule_hr_leave_allocation_approver_read`; the „მელოდება მე“ filter and the approval checks use the same list.
- Consequences: someone who stops being a head keeps reading the requests stored before.

### D-17: Handing a task over („გადაწერა“) and the log of main-responsible changes
- Date: 2026-11-28 (owner: the one a task was given to must be able to pass it on when he was chosen by mistake, then
  stop seeing it; a report of how often and who / when / how many times)
- Context: the responsible could already edit the field, but once he was no longer on the task the save itself hit the
  access rules (the record is read back), and nothing countable was kept - `task_log` writes the change as a chatter note
  with `mail_notrack`, so there are no `mail.tracking.value` rows to report on.
- Standard checked: field tracking (switched off by `task_log`, and not groupable by from / to / who), automated action
  (cannot finish the save of a user who loses access in the middle of it), OCA `auditlog` (raw log, no report by task).
- Decision: `models/task_handover.py` - the field „მთავარი პასუხისმგებელი“ is changed right on the form by the
  responsible, assignees, reviewers and administrators (owner: no separate button); since 19.0.1.183.0 choosing another
  person opens a dialog that asks for the reason (owner, 2026-11-29; widget `sh_responsible`, `static/src/task_handover`),
  the task is handed over at once and a form save without a reason is refused. The same dialog is shown when a task
  whose assignees were changed is saved (owner, 2026-11-29: assignees too; `FormController.onWillSaveRecord`); the first
  assignees of a task need no reason. `sh_can_handover` is computed on the saved task - a field that turns read-only
  while it is edited is left out of the save (the bug of 181-183: only administrators could really change it).
  `web_save` sets
  the new responsible apart from the rest of the save, as superuser after the check; the former responsible leaves the
  shared chat if he has no other role and the new one gets a notice with the reason. Every change (any path) of the
  responsible or of the assignees is stored in `steelhouse.task.responsible.change` (`kind`, with the reason);
  report „რეპორტინგი - პასუხისმგებლის და შემსრულებლის ცვლილებები“ (list / pivot / graph, standard views); `rule_sh_responsible_change`.
- Consequences: changes made before this version are not in the report; setting the first responsible is not counted.

### D-18: The department of a task follows its main responsible
- Date: 2026-11-30 (owner: a main task may belong to one department and a step of its sequence to another; the step must
  stand in the department that does it - chosen or filled automatically; when the responsible is changed the task moves
  as well, steps and main tasks alike; the existing open steps are to be moved too)
- Context: the step form already had the field „დეპარტამენტი“, pre-filled with the department of the main task; people
  picked a person of another department and left it - 77 of 724 steps (74 open) stood in a department their responsible
  does not belong to, so they were missing on the board of the department that does the work.
- Standard checked: automated action on `project.task` (cannot fill a field of the OWL step form; for the move it would
  need the same Python: nearest department with a board, heads of several departments), `hr` "department of the user"
  (no link from a department to a board - that is `project.project.sh_department_id`, ours).
- Decision: `models/task_department.py` - `sh_chain_users` returns every user's own board and the step form sets the
  department when the responsible is chosen (still editable; a department chosen by hand is kept, context
  `sh_dept_chosen`); a later change of `sh_responsible_id` moves the task to the board of the new responsible unless he
  works in / below or heads the task's department. `sh_number` is not changed by a move. One-off:
  `deploy/move_steps_to_responsible_department.py` for the open steps. 19.0.1.186.0 (owner, 2026-11-30: a filter by
  department must find such a step): stored `sh_main_task_id` / `sh_step_foreign`; a step that stands in another
  department than its main task is shown as a card of its own on boards, lists and „ყველა დავალება“.
- Consequences: a moved task keeps the number with the old department code; users without an employee card or whose
  departments have no board up the tree do not move a task; a head of several departments counts by his employee card.

### D-19: The lists on a task card are shown whole; the "button" shortcut of the text editor is hidden
- Date: 2026-12-01. Status: accepted (owner, in chat, before the training of 2026-12-02).
- Context: the card of a main task showed the first 6 items of „თანმიმდევრობა“ / „ქვედავალებები“ and a link
  "... კიდევ N · სრულად გახსნა" - a sequence of 12 steps could not be read on the board. On an empty line of a
  description the editor offers a "button" shortcut (a link drawn as a button) that the users do not need.
- Standard checked: the card list is our own widget (`static/src/card_lists`), no setting applies. `html_editor`
  has no setting for the quick buttons (`power_buttons` is a plugin resource, `main/link/link_plugin.js`).
- Decision: the widget lists every item (the cap and the link are removed). The shortcut is hidden with one style
  rule, `.o_we_power_buttons .power_button.fa-square`, in `static/src/task_form/task_form_design.scss` - no patch
  of the editor; the command stays in the "/" menu. 19.0.1.187.0.
- Consequences: a card with a long open list grows tall (the list is closed by default); the rule hides the
  shortcut in every backend text field, and depends on the icon class of the standard button.

### D-20: „მთავარი დავალებები“ (was „პროექტები“) shows main tasks only; the user's own step stands out in the sequence
- Date: 2026-12-01. Status: accepted (owner, in chat). Changes D-17 and D-18 for this one page.
- Context: on the page of all tasks („პროექტები“) a person with a step in a sequence saw the step as a card of its
  own next to the main task - two steps under one main task gave two more cards. The owner: a step has its own
  stages, on this page only the main tasks are wanted, and the page is to be called „მთავარი დავალებები“. In the
  „თანმიმდევრობა“ tab a person had to scroll sideways and read every card to find the step that is his.
- Standard checked: the page is our own action (`action_sh_all_tasks`) with our domain; the sequence is our own
  widget (`static/src/task_chain`). No standard setting applies.
- Decision: the action and its button are renamed; its domain is `sh_is_step = False` (the steps the user is main
  responsible of and the steps of another department are no longer cards here; department boards and
  „ჩემი დავალებები“ are unchanged). `sh_chain_data` marks the steps the user performs or is responsible of
  (`mine`); the widget draws them bold in dark lilac with a tag „შენი დავალება“ and opens scrolled to the first
  unfinished one. The step card says „ეტაპი“ instead of „სტადია“. 19.0.1.189.0.
- Consequences: on „მთავარი დავალებები“ a filter by department no longer finds a step that stands in another
  department than its main task (it is still a card on that department's own board); the filter „მხოლოდ მთავარი
  დავალებები“ of this page is removed as redundant.

### D-21: The main task's card tells the viewer about his own step
- Date: 2026-12-02. Status: accepted (owner, in chat; wording chosen by the owner).
- Context: the card of a main task is shown with its list closed („თანმიმდევრობა 1/12“). A person with a step in
  the sequence could not tell from the board that the turn of his step had come, or that the reviewer had sent
  it back - he had to open the list or go to „ჩემი დავალებები“.
- Standard checked: a kanban card can only show fields of its record; activities and inbox notifications tell
  about the turn once and are not the state of the card. No setting applies.
- Decision: two computed, not stored fields on `project.task`, per viewer (`depends_context('uid')`):
  `sh_my_step_state` (`returned` / `turn` / `wait`) and `sh_my_step_text` ("N. step name"), shown as one line on
  the card of a main task: „დასარედაქტირებელი“ (red) / „შესასრულებელი“ (green) / „მოლოდინში“. `returned` comes
  first; nothing is shown for a step that is with the reviewer or finished. 19.0.1.191.0 - 192.0.
- Consequences: one more walk over the sequence per main-task card on a board; the number is the place in the
  card's list (1..n), not the step number of the „თანმიმდევრობა“ tab, where parallel steps share a number;
  the step card of „ჩემი დავალებები“ still says „შენი ჯერია“.

### D-22: HR names the first approvers of an employee's time off on the card
- Date: 2026-12-02. Status: accepted (owner, in chat: „გააკეთე“; owner's own idea was 1 / 2 steps and both
  approvers per employee - the simpler variant below was chosen).
- Context: the first approver is computed from the chart (D-5, B-20). For people who head a unit in one place and
  sit in another (ანა ხაბულიანი, მამუკა ივანაშვილი, ნინო გოგიძე, ნანა როსტომაშვილი, სალომე მამაგულიშვილი) the
  result is not what the company wants, and HR had no place to say it; more such people will come.
- Standard checked: the card's „შვებულება“ approver (`leave_manager_id`) - one person only, and Odoo rewrites it
  whenever the manager changes, so the code ignores it when it equals a chart head; the type's validation
  (`leave_validation_type`) is per type, not per employee.
- Decision: `hr.employee.sh_leave_approver_ids` (many2many `res.users`, HR only), on the card next to the
  approvers. Filled -> exactly these people give the first approval (all of them, a person on leave replaced by his
  deputy), then the type's responsible (the director's assistant); only the assistant in the list -> one approval.
  Empty -> the chart rules as before. 19.0.1.69.0. 19.0.1.70.0 (owner: three fields were confusing): the card shows
  the result as „ახლა ამტკიცებს“ (`sh_leave_approval_path`, computed, read-only); Odoo's „HR პასუხისმგებელი“
  (`hr_responsible_id`, no part in time off) and „შვებულება“ (`leave_manager_id`) are hidden on the card - the
  latter still counts where it was set before (e.g. სოფიკო ერაძე for მარიამ პაპაშვილი).
- Consequences: the second approver stays one for all (the type's responsible); requests already waiting keep the
  approvers they were created with until they are changed.

### D-23: Every employee can choose any department when creating a task
- Date: 2026-12-02. Status: accepted (owner, in chat). Changes the project part of the visibility rules.
- Context: on the form of a new task the field „დეპარტამენტი“ listed only the boards the user could read (his own
  department, the ones he heads or was given, the ones with a job of his), so a task for another department
  could be created only through „თანმიმდევრობა“ (which works as superuser). The owner: every user must be able to
  choose the department and the main responsible. The responsible was already free (any internal user).
- Standard checked: record rules - the list of a many2many field is limited by the read rule of
  `project.project`; a domain or context on the field cannot widen it. Configuration (the rule) is enough, no code.
- Decision: the global rule `rule_sh_project_department` gets one more leaf `('sh_is_department', '=', True)`:
  every internal user reads every department board. The task rules are unchanged. 19.0.1.195.0.
- Consequences: every department board is listed for everyone in „დეპარტამენტები“ and in the department filters;
  a board of another department shows only the tasks the user may see (usually none). Concrete projects stay
  limited as before. Changing the department or the responsible of a saved task is unchanged (D-17).

### D-24: The reviewers of a task are chosen on the form, not only by administrators
- Date: 2026-12-02. Status: accepted (owner, in chat).
- Context: „შემმოწმებლები“ was read-only on the task form for everyone but administrators (`readonly="not
  sh_is_admin"`); the creator became the reviewer and could not name anyone else. The owner: users must be able to
  change it.
- Standard checked: the restriction was only the `readonly` attribute of our own view - no code, no rule.
- Decision: the attribute is removed. Whoever creates a task chooses the reviewers (left empty - the creator, as
  before); on a saved task the field follows the general edit rule (D-17): main responsible, reviewer, administrator.
  19.0.1.196.0.
- Consequences: a reviewer can hand the review to someone else and, if he is nothing else on the task, then no
  longer edits it (he still sees it when he created it).

### D-25: A sub-task and a sequence step have one assignee
- Date: 2026-12-04. Status: accepted (owner, in chat: „ქვედავალების შემსრულებელი შესაძლებელია იყოს მხოლოდ 1 ადამიანი“).
- Context: steps of a sequence were saved with two or more „შემსრულებლები“ (e.g. SAL-0023); the step pop-up of
  „თანმიმდევრობა“ added the chosen responsible to the assignees instead of replacing the person.
- Standard checked: `project.task.user_ids` is a many2many with no setting for a maximum; the form widget
  `many2many_avatar_user` has no limit option; an automated action cannot refuse a save with a message.
- Decision: `models/task_one_assignee.py` - a constraint on `user_ids`: a task with `parent_id` or `sh_is_step` is
  saved with at most one assignee (error on save); skipped for internal flows (`sh_flow_internal`). The step pop-up
  replaces the assignee of a step with the chosen responsible. Main tasks keep several assignees. 19.0.1.197.0.
- Consequences: steps saved before the rule keep their assignees until someone edits them - then one must be
  removed; a task that has several assignees and is later linked into a sequence is not checked.
- Update 2026-12-04 (19.0.1.198.0, owner in chat): on the form a second person picked for a sub-task / step
  replaces the first one (onchange with a notice) instead of failing on save.

### D-26: The app icon is the company's mark
- Date: 2026-12-04. Status: accepted (owner, in chat: picked variant 1 - the four-square mark on dark blue - „ეს დააყენე, ოღონდ კარგი ხარისხის“).
- Context: added to a phone's home screen, the site showed a grey letter / Odoo's icon instead of ფოლადის სახლი's.
- Standard checked: Odoo 19 has the parameter `web.web_app_name` (name only); the manifest icons, the iPhone
  `apple-touch-icon` and the offline page picture are fixed paths under `web/static/img` - no setting, no
  automated action, no OCA module installed here for it.
- Decision: `controllers/app_icon.py` inherits `WebManifest` (icons 192/512/1024, theme colour #0f2a4a, offline page
  picture) and sends `/apple-touch-icon.png` to the icon; `views/app_icon_templates.xml` adds the iPhone icon to
  `web.layout` (login page too) and removes Odoo's from `web.webclient_bootstrap`. Pictures: `static/img/app_icon`
  (drawn from the owner's photo of the mark, rendered sharp). 19.0.1.200.0.
- Consequences: a phone that already has the old icon keeps it - remove it from the home screen and add the site again.

### D-27: The people of the steps are assignees of the main task
- Date: 2026-12-04. Status: accepted (owner, in chat, after the mockup on real screens: „კარგია გააკეთე“; removal rule
  „ა2“; existing tasks: all of them, Excel imports included, with an easy undo per task).
- Context: the main task of a sequence listed only the people put on by hand (e.g. ADM-0132: one assignee, 12 steps
  done by 12 other people); 11 open main tasks missed the people of their steps.
- Standard checked: `project.task` dependencies (`depend_on_ids`) do not touch `user_ids`; an automated action on
  "updated" cannot follow the chain to its end nor tell who came from a step (needed to take them off again and to undo).
- Decision: `models/task_step_assignees.py` - after a write / create / delete that changes a step's assignees, the links
  or the state, the main task (`_sh_chain_main`) gets the people of its open steps; each one is written in the new
  model `steelhouse.task.step.assignee`; a person no longer on any open step is taken off only if he came from a step
  (ა2). No reason dialog; the change log gets the reason „ნაბიჯიდან ავტომატურად“. Steps do not take the main task's
  assignees (unchanged). Tags from a step are green with „⛓“ (widget `sh_assignees`). Existing open main tasks filled
  on upgrade (`migrations/19.0.1.201.0`, source „backfill“). Undo: `deploy/revert_step_assignees.py` (task numbers or
  a department) - takes off the logged people and sets `sh_step_auto_off`. 19.0.1.201.0.
- Consequences: a person taken off the main task by hand comes back while he is still on an open step; added
  assignees see the task and join its chat; repeated copies keep the marks.

### D-28: The time off report gets a list cut („სიით“)
- Date: 2026-12-06. Status: accepted (owner, in chat: „გააკეთე“; format given by HR: first name, last name, position,
  period, status, the direct head's approval - "enough for now").
- Context: the report had three cuts (months / types / statuses) with numbers of days; HR needs a plain list of the
  requests with the position and the head's approval.
- Standard checked: „შვებულება → მენეჯმენტი“ list + Odoo's export (saved export template) gives employee, position,
  dates, status and the first approver, but one name field (no first / last name), Excel only, and the equal heads'
  partial approvals (`sh_head_approved_user_ids`) and who is still awaited are not exportable.
- Decision: a fourth cut in the existing report (`models/leave_report.py`, `VIEWS['list']`): one line per request;
  the name split at the first space; position = `job_id`, else `job_title`; period = dates (type, days); status;
  the direct head's approval = the first approval: „✔ who approved“, „⏳ ელოდება: who“, „✖ უარყოფილია“ (no date).
  Same filters; Excel and PDF of the same table. No new field or model. 19.0.1.71.0.
- Consequences: a name of three words puts the last two in „გვარი“; a refused request does not say at which step.

### D-29: Knowledge base = Odoo eLearning (`website_slides`)
- Date: 2026-12-07. Status: accepted (owner, in chat: „ახლა გვინდა რომ elearning დავამატოთ“, content managed by HR and
  the administrator - „კი“, „დაიწყე“).
- Context: the company wants one place for video lessons (or links to them), useful information about the company,
  internal rules and the user manuals.
- Standard checked: Odoo „Knowledge“ - Enterprise only; OCA `document_page` (wiki pages, no video, no progress,
  19.0 port not checked); files / links on the home page - no structure, no progress. eLearning (`website_slides`,
  Community, with Georgian translation) has courses with sections, videos by link (YouTube / Google Drive / Vimeo),
  articles, PDF documents, access for signed-in users or members only, who finished what, quizzes.
- Decision: install the standard `website_slides` (pulls `website`, `website_mail`, `website_profile`); no custom code.
  Configuration by `deploy/setup_elearning.py` (Odoo shell): the website's homepage is `/odoo` (employees still land
  on the login / the backend); the login page keeps Odoo's own look (`website.login_layout` switched off); the time
  off officers (`hr_holidays.group_hr_holidays_user` - every user has `hr.group_hr_user` here) imply the eLearning
  officer group (they and the administrator add content); a menu „სასწავლო კურსები“ (`/slides`) for every employee; first courses with the
  user manuals as PDF, visible to signed-in users only.
- Consequences: the module `website` is hard to uninstall cleanly - backup before; the login page and `/` now go
  through the website layer; video files (mp4) cannot be uploaded - they go to YouTube (unlisted) / Google Drive and
  are added by link.

### D-30: Every employee creates a concrete project on the task form
- Date: 2026-12-07. Status: accepted (owner, in chat: „უნდა შეეძლოთ ხელით შექმნა პროექტის“).
- Context: the field „პროექტი“ of a task (`sh_project_id`) only chose from a list (`no_create`); the list was empty -
  no concrete project existed, and only project administrators (9 people) may create one, on a page with no menu
  (`/odoo/sh-projects`). Employees could not put a project name on a task.
- Standard checked: Odoo's quick create of a many2one („შექმნა …“) needs the create right on `project.project`,
  which only „პროექტი / ადმინისტრატორი“ has; giving that group to everyone also gives every board and task.
  A separate access row with create for all users would let them create departments and projects anywhere.
- Decision: the field allows quick create only (`no_create_edit`, context `sh_task_project`);
  `project.project.name_create` with that context creates the concrete project with sudo, the employee is its
  project manager; a project with the same name (letter case aside) is reused instead of a second one. Outside
  the field the rights are unchanged. `models/project_project.py`, `views/project_task_views.xml`. 19.0.1.202.0.
  Update 19.0.1.204.0 (owner: „ყველას უნდა ჰქონდეს უფლება შექმნის, როგორც ადმინს“): the web client hides „შექმნა …“
  from a user without the create right on the model (`can_create` in the view), so the field did not offer it;
  every internal user now has read + create on `project.project` (`access_sh_project_project_employee_create`),
  also on the projects page; `create` refuses a department board or a template to non-administrators.
- Consequences: a name typed differently makes a second project; an employee sees in the list only the projects
  of `rule_sh_project_department` (his own, those with a job of his) - another one is reached by typing its
  exact name; projects are renamed / merged by administrators on `/odoo/sh-projects`.

### D-31: The main task of a sequence is accepted only after all its steps are finished
- Date: 2026-12-07. Status: accepted (owner, in chat, with a screenshot of CALL-0028: „მთავარ დავალებაზეც არ უნდა
  გაჩნდეს მიღების ღილაკი, სანამ ყველა ქვედავალება არ შესრულდება და შემოწმდება“).
- Context: the main task never waited (it is the whole job) and the people of the steps are its assignees (D-27).
  The person of a locked second step saw „მიღება“ on the main task and moved it to „მიმდინარე“ while the first
  step was still on review.
- Standard checked: Odoo's dependencies give „waiting“ (`04_waiting_normal`) to a task whose previous tasks are
  open, but the module takes the main task out of it on purpose (`task_chain_main.py`); no setting ties a
  button to the state of other tasks.
- Decision: `models/task_step_wait.py` - while a step of the sequence is open (not done and confirmed, not
  cancelled) the main task cannot be accepted by anyone: the button „მიღება“ is hidden (`sh_step_wait`) and the
  stage change to „მიღებული“ / „მიმდინარე“ is refused in `_sh_check_not_waiting`. Unchanged: the main task still
  goes to „მიმდინარე“ by itself when its first step is started (`task_phase.py`, internal flow); a step starts
  when the tasks before it are finished or with „▶ შემდეგის დაშვება“. 19.0.1.203.0.
- Consequences: a main task is not started by hand before its steps; main tasks accepted before the rule stay.

### D-32: A sequence step's sheet shows only what its own work needs
- Date: 2026-12-07. Status: accepted (owner, in chat, after the mockup on the real ADM-0054: „თანმიმდევრობა ... გააქრე არაა საჭირო“, „კი გააკეთე“).
- Context: a step opened (also as a pop-up) showed the whole sequence editor, project, customer, extra viewers,
  repeat, „დამატებით“ (category, branch) and the template button - all of them belong to the main task and confused people.
- Standard checked: the task form has no per-kind layout; `invisible` on the inherited view is the standard way.
- Decision: `views/project_task_views.xml` - with `sh_is_step` the fields `sh_project_id`, `partner_id`,
  `sh_extra_viewer_ids`, `sh_repeat`, the „დამატებით“ block, the button „შაბლონად შენახვა“ and the tab
  „თანმიმდევრობა“ are hidden; the sheet opens on „აღწერილობა“. Main tasks unchanged. 19.0.1.205.0.
- Consequences: the sequence of a step is seen and changed only on its main task.

### D-33: Courses - invitation by department, scheduled publishing, course deadline with a reminder
- Date: 2026-12-07. Status: accepted (owner, in chat: „დავიწყოთ მე გავტესტავ“); installed on the live server
  2026-12-07 (`steelhouse_elearning` 19.0.1.0.0).
- Context: testing D-29 with HR, the owner found the standard flow too scattered (publishing a content needs the
  website page) and asked for: invitations one by one / by department / everyone, a publish switch, publishing at a
  set time, a deadline per course with a reminder to those who have not finished.
- Standard checked: „Add Attendees“ / „Invite“ (`slide.channel.invite`) - partners one by one, no departments;
  „Auto Enroll Groups“ (`enroll_group_ids`) - user groups, not departments; `is_published` - switch only on the
  website page; no scheduled publishing, no course deadline, no reminder in `website_slides`; automated actions
  (`base_automation`) could publish on a date field, but the field itself and the reminder to unfinished members
  would still need code. OCA: nothing for 19.0 found.
- Decision: new module `steelhouse_elearning` - the invite window extended (everyone / departments /
  employees, a notification by the user's own setting), the content list's publish column as a switch,
  `sh_publish_date` + cron, course `sh_deadline` + `sh_reminder_days` + daily cron.
- Consequences: the standard invite e-mail (composer, needs the sender's e-mail and SMTP) is replaced by an Odoo
  notification routed by each user's setting; e-mail users get it only once SMTP is set up; employees without a user
  are skipped; the publish cron runs every 15 minutes (a content appears up to 15 minutes late).
- Update 2026-12-07 (owner testing, 19.0.1.1.0-19.0.1.4.0): „Invite“ hidden (only „Add Attendees“ is used); „Contact
  Attendees“ (`mass_mailing_slides`, opens the e-mail marketing builder - e-mail only, templates, A/B tests) is
  replaced by a plain window `steelhouse.course.message` (text, „only unfinished“) sent as an Odoo notification -
  owner: „მხოლოდ სიტყვიერად ჩაწერონ რაც უნდათ და ის გაუშვან“.
- Update 2026-12-07 (owner testing, 19.0.1.5.0-19.0.1.17.0):
  - completion only by the system („თავად უნდა ნიშნავდეს პროგრამა“): the manual done circle / „Mark Done“ / „Mark To Do“ are removed from the templates; a non-video content of a documentation course is marked done on opening (standard does it for training courses only); a material with questions only after the quiz is passed;
  - a video is opened in the fullscreen player (`?fullscreen=1`), the only place where Odoo tracks the end of a YouTube / Vimeo video;
  - quiz feedback per material: after every try / after N tries / never („მეორე ცდაზე ყველა ჩააბარებს“); the right answer is no longer written into the page for employees; score line „N-დან M არასწორია, სწორია X%“;
  - several-answers questions („რამდენიმე პასუხის არჩევა“): standard checked - one answer per question; survey „Certification“ supports multiple choice but is a separate app with its own editor - not used; a question is right only with exactly all right answers; a one-answer question must have exactly one right answer; such a question is edited in the backend only (the website editor knows one right answer);
  - PDF fitted to the width; Article text edited in the backend form under the title; visibility without „link“; the course's followers limited to its members (setup script).

### D-34: Courses look - the owner's visuals on the website, the task-app look in the backend
- Date: 2026-12-07. Status: accepted (owner, in chat: „დაიწყე“ on Milestone 5; then „ისეთი როგორიც გვაქვს დავალებების მართვაში“, „რომ საერთო სურათში არ იყოს ამოვარდნილი სტილიდან“).
- Context: the owner gave 46 mockups (`ვიზუალი/kursebi_vizualebi_v2`) of the courses pages; answers: only the courses change, other apps keep their colours; a course without an image gets a coloured cover with an icon.
- Standard checked: website theme options (colours, fonts) change the whole site, not the eLearning layout; the backend has no per-app theme; the course image is an upload only.
- Decision: in `steelhouse_elearning` - website: `website_theme.scss` under `body.o_wslides_body` + template inherits (cover block `sh_course_cover`, content type tile); field `slide.channel.sh_cover_icon` with the standard `color`; backend: values of `steelhouse_task_flow` task form / task card in `backend_theme.scss` under `body.o_sh_elearning_app` (a menu-service JS sets it while „კურსების მართვა“ is open), course / content kanban inherits (colour bar, icon tile, „გამოქვეყნებულია“ pill, content tile in the course colour). The first backend version (light-purple top bar, mockup tables) was replaced by the task-app look at the owner's request. 19.0.1.18.0 - 21.0. Update 2026-12-08 (19.0.1.22.0): „ყდის ხატულა“ hidden from the course form at the owner's request (only the colour is chosen); the field stays, new courses get the cap. Update 2026-12-08 (19.0.1.23.0 - 24.0, owner: „გარეთ არ გავიდეს“, „აქ დამატება საერთოდ არ მჭირდება“): no „Share“ (course side card, content page, fullscreen player - template inherits); content is added only in „კურსების მართვა“ - „Add Content“ / „Add Section“ and the article pencil (`enable_editor`) hidden on the course pages (CSS), the website top bar „+ ახალი“ / „რედაქტირება“ / phone preview only for website designers (`website.WebsiteSystrayItem` template extension, `static/src/website_no_edit/`) - HR has the restricted editor group only because the eLearning groups imply it.
- Consequences: no data or flow change; a new Odoo version may move eLearning classes - the look is checked after upgrades; content kanban always shows the type tile (not the PDF thumbnail).

### D-35: Time off - quarters given a year ahead, a request split between quarters, holidays only New Year and Easter
- Date: 2026-12-08. Status: accepted (owner, in chat: „დაიწყე“; „რომელ კვარტალშიც გადის იმ კვარტლიდან მოაკლოს“).
- Context: the daily job gave only the current quarter, so a request for a later quarter was refused; the company keeps only New Year and Easter as public holidays; some people work on Saturday / Sunday.
- Standard checked: weekend days - Odoo counts time off by the employee's working schedule (tested: Mon-Sat = 6 days with a Mon-Sat schedule, 5 with the standard one) - configuration only, no code; a request across two allocations - standard Odoo already takes each part from the allocation of its dates (tested: 29.03-06.04.2027 = 3 days Q1 + 4 days Q2); public holidays are plain records - deleted by hand.
- Decision: `_sh_sync_quarter_allocations` gives up to 4 periods - the current one (or the first, when it has not started) and the next ones starting within one year; a current quarter given by hand counts as one of the 4. The balance view (`steelhouse.leave.balance`) splits a request across periods the same way (working days of the schedule inside the period, public holidays excluded). 12 public holidays of 2027 deleted (backup `steelhouse_20261208_0651_before_holidays_cleanup.dump`). 19.0.1.72.0.
- Consequences: 281 future quarter allocations created on 2026-12-08 (6 days each; days of existing quarters untouched); if HR changes an employee's quarter start, the future quarters already made are not moved - fix by hand; employees without a quarter start get nothing (11 now).

### D-36: A reviewer who marks the task done confirms it at the same time
- Date: 2026-12-08. Status: accepted (owner, in chat: „თუ თვითონვე იქნებიან შემმოწმებლები აღარ დასჭირდეთ დადასტურება“).
- Context: on a sub-task or a step where the doer is also the reviewer („შემმოწმებელი“), "✔ შესრულებულია" sent the task to „შემოწმებაზე“ and the same person had to open „დადასტურებები“ and confirm their own work.
- Standard checked: Odoo Community has no approval step on `project.task` - the reviewer, „შემოწმებაზე“ and „დადასტურებები“ are this module's own flow, so there is no setting to switch; an automated action on the stage cannot tell who pressed the button and would skip the final-project and reviewer checks.
- Decision: `models/task_self_review.py` - when the person who sends a task to review is one of its reviewers (form button, step switch, card moved to „შემოწმებაზე“), the task goes on to „დასრულებული“ at once with a chatter note; the review notice to the other reviewers is not sent. 19.0.1.208.0.
- Consequences: a task with several reviewers is closed by the one who is also the doer, the others are not asked; the „საბოლოო პროექტი“ dialog is not shown on this path (the note can be added on the task); tasks reviewed by other people work as before.

### D-37: Courses - a quiz uploaded from a Word file
- Date: 2026-12-08. Status: accepted (owner, in chat: Word chosen; „დაიწყე“).
- Context: HR prepares tests in Word and wants to upload them instead of typing every question and answer.
- Standard checked: eLearning has no quiz import - questions are typed one by one on the „ქვიზი“ tab; Odoo's „Import“ (Excel / CSV) can load `slide.question` with its answers, but only in Odoo's column format - the owner chose Word.
- Decision: wizard `steelhouse.quiz.import` (button „ტესტის ატვირთვა (Word)“ on the content form): a question = a paragraph, the answers under it, an empty line or a number („1.“) starts the next question, „*“ = right answer, two or more „*“ = `sh_multiple_answers`; add or replace the existing questions; the .docx is read as a zip with XML (no new library); every question needs 2 answers, one right and one wrong (the standard rule) - otherwise nothing is saved and the message lists the questions; sample file `static/src/quiz_import/quiz_sample.docx`. 19.0.1.26.0; 19.0.1.27.0 - the rule with an example right under the file field (owner).
- Consequences: only text is read (no pictures / tables, no Word auto-numbering); answers must not start with a number („1)“), it would start a new question; old `.doc` and PDF are refused with a hint to save as .docx.

### D-38: Snowflakes falling over the top bar
- Date: 2026-12-08. Status: accepted (owner, in chat: „მინდა რომ ასე ცვიოდეს ფიფქები ჩვენთანაც“, with a screenshot of another Odoo of the same team). Installed on the live server 2026-12-09 (19.0.1.1.0).
  The same day the app icon of D-26 (`steelhouse_task_flow/static/img/app_icon/*.png`) was replaced by the snow-covered
  login logo (owner: „შენი გაკეთებულია ეგ ფოტო და ჩასვი“); the four-square icon is in the git history.
- Context: a seasonal look - snow over the top bar in every app, also while moving between apps; the logo snow-covered („ლოგო იყოს დათოვლილი“).
- Standard checked: Odoo Community has no seasonal theme or top bar decoration setting; OCA `web_responsive` changes the apps menu only.
- Decision: a separate module `steelhouse_snow` (CSS + two SVG tiles on `.o_main_navbar::after`, taken from the team's own `fmg_snow`; on the login page `login_snow.svg` - snow caps drawn over the logo of `login_brand.png`, laid over the picture with the same fit) - separate so that it is installed and removed without touching `steelhouse_task_flow`. 19.0.1.1.0.
- Consequences: no data; uninstall to switch off; the login caps must be redrawn if the brand picture changes; the snow ignores the "reduce motion" system setting on purpose.

### D-39: „დაწყების მოთხოვნა“ is decided by the main responsible in „დადასტურებები“
- Date: 2026-12-09. Status: accepted (owner, in chat: „იქნებ დადასტურებებში გავუშვათ?“, „მთავარ პასუხისმგებელს უნდა
  მიუვიდეს დასადასტურებლად“, „წინა თუ იქნება ღია და დაუდასტურა, შეუძლია მანაც დაიწყოს“). On the live server since 2026-12-09 (19.0.1.209.0).
- Context: the request (`task_start_request.py`) was only a note with a notification to all people of the open previous
  tasks; nobody had to answer, and the notification was easy to miss.
- Standard checked: task dependencies (`depend_on_ids`) have no request / approval; the „Approvals“ app is Enterprise;
  an activity (`mail.activity`) is a to-do without an allow / refuse result on the waiting task.
- Decision: the request waits for one decision - of the main responsible of the main task the step belongs to (a task
  outside a main task: the main responsible of its open previous tasks; without one - the reviewers, then the author;
  an administrator may always decide). It is shown in „დადასტურებები“ as a group „დაწყების მოთხოვნები“ with „დაშვება“ /
  „უარი“ (reason required). „დაშვება“: the open previous tasks no longer block this task (start, review, done) - both
  are worked on at the same time; the main task still waits for all its steps. „უარი“: it keeps waiting, the asker
  is told the reason and may ask again after an hour. Only the deciding person is notified.
- Consequences: five new stored fields on `project.task` (`sh_start_request_state`, asker, decision user /
  date / reason); „▶ შემდეგის დაშვება“ on a held previous task (`task_hold.py`) stays as it is.

## D-40 — App „კონფიგურაცია“: every app's configuration menu in one app, seen by the main administrator only
- Date: 2026-12-09. Owner in chat: „კონფიგურაცია ატვირთე მხოლოდ ადმინზე, სხვა ვერავინ ვერ უნდა ხედავდეს“, „ცალკე
  აპლიკაციაში უნდა იყოს ყველა კონფიგურაცია ერთად“, „მხოლოდ ერთი მომხმარებელი“. On the live server since 2026-12-09.
- Context: the „კონფიგურაცია“ / „პარამეტრები“ menus sat inside each app and were shown to the managers of that app
  (project managers, HR officers, time off officers, course managers).
- Standard checked: a menu (`ir.ui.menu`) has a parent and groups - both are plain configuration; no code is needed.
- Decision: configuration only, by `deploy/setup_config_app.py` (no module): a group „კონფიგურაცია (მხოლოდ
  ადმინისტრატორი)“ whose only member is the main administrator (`base.user_admin`), a top menu „კონფიგურაცია“ for
  that group, and ten configuration menus moved under it and named after their app (დავალებები, თანამშრომლები,
  შვებულება, კადრები, კურსები, დისკუსია, კალენდარი, კონტაქტები, ვებსაიტი, ელფოსტით მარკეტინგი). The app „პარამეტრები“
  (Settings) is not touched. The script has `rehearse` / `save` / `undo`; the old place of every menu is kept in the
  system parameter `steelhouse.config_app`.
- Consequences: HR, time off officers and course managers no longer have the menus of time off types, public
  holidays, accrual plans, job positions, „კადრები -> პარამეტრები“, course groups - the administrator does it, or the
  person is added to the group. Only the menus are hidden: access rights are unchanged, a direct link still opens.
  An upgrade (`-u`) of a module that owns a moved menu puts it back - run the script with `save` again.

## D-41 — One look in every app: blue (pictures `davalebebi_lurji`), replaces the plum of Milestone 8.2
- Date: 2026-12-09. Owner in chat: „davalebebi lurji ქვია ამ ფოლდერში - ამ სტილში გადააკეთე ყველა მოდულში ყველაფერი,
  ახალი ფუნქციონალი არ დაამატო“ (15 pictures of the tasks part in blue: a navy top bar, blue buttons and marks, a
  soft blue-grey page). Earlier the same day the tasks part was moved to the Time Off plum (19.0.1.211.0); in
  Milestone 8 a dark-blue accent with Time Off recoloured had been rejected - this decision overrides both.
- Standard checked: Odoo Community has no backend colour setting; the colours are scss variables
  (`$o-community-color`, `$o-brand-odoo`, `$o-brand-primary`, all `!default`) in `web._assets_primary_variables` -
  a module may put its own file before the standard one. OCA `web_responsive` does not set colours.
- Decision: new module `steelhouse_theme` (depends on `web`, scss only): the colour variables (top bar `#235291`,
  primary `#2f6aa8`), a soft page behind boards and form sheets, dropdown lists and menus as rounded cards in every
  app. The plum / violet accents written in the scss / xml / js files of `steelhouse_task_flow`, `steelhouse_hr`,
  `steelhouse_hr_tasks`, `steelhouse_elearning` (backend and website) are moved to the same blue hue by one
  mapping (638 places, 39 files); status, priority and overdue colours are not touched. Board columns: one soft
  blue-grey tint with a bar in the column's colour, the header plain.
- Font and logo (owner, same day: „ერთნაირი შრიფტი უნდა იყოს მთლიანად“, „ლოგოც გვინდა ზედა ზოლში“): one family for
  the backend, the login page and the website - Noto Sans Georgian (Georgian + Latin, variable weight, SIL Open Font
  Licence), three woff2 files served by the module, set through `$o-system-fonts` / `$o-headings-font-family`; the
  company emblem (cut from the company logo) on a white tile before the app name in the top bar - CSS only.
- Not done (the pictures differ here): outline icons instead of FontAwesome.
- Consequences: the scss variables named `$sh-plum...` now hold blue values; the colours are still written file by
  file (no shared palette); video manuals and user manuals show the old colours; uninstalling `steelhouse_theme`
  returns only the standard Odoo colours.

## D-42 — Everyone sees the tasks of the departments he works in
- Date: 2026-12-09. Status: accepted (owner, in chat: „ექსელის მიხედვით თანამშრომლებს ის დეპარტამენტები უნდა უჩანდეთ, რაშიც არიან“). Changes D-4 („being in a department is not enough“).
- Standard checked: no code - the existing per-person setting „დავალებების ხილვა → დეპარტამენტები“
  (`res.users.sh_see_department_ids`, task_visibility.py, D-4) already gives every task of a department with its sub-departments.
- Decision: `deploy/setup_department_visibility.py` adds, per person, the whole departments of the client's Excel
  „თანამშრომლების სია“ (column „დეპარტამენტი“, and „დამატებითი დეპარტამენტი“ when it is another department, not a
  unit of the same factory); where Excel and Odoo differ (მარინა ქევანაშვილი, ლია სალთხუციშვილი, მარიამ დევნოსაძე) both;
  six bookkeepers / curators got the departments of the owner's message (photo, „ფოლადის სახლი (259)“ left out).
  Only additions - people, subordinates and departments set before stay. The 4 administrators already see everything.
  The plan file is made from the Excel and not kept in git (personal data). Run on the live server 2026-12-09:
  83 people, backup `steelhouse_20261209_1201_before_dept_visibility.dump`.
- Consequences: e.g. the sales department sees ~350 tasks instead of ~130; seeing is not changing (edit rights
  unchanged). Exceptions who must see every department - later, from the owner („ყველაფერს ხედავს“ on the same page).
  A new employee gets his departments by hand on that page (or by re-running the script with a new plan).
- Exceptions who see every department (owner, 2026-12-09, set by hand on the live server): ზეზვა სალთხუციშვილი,
  გიორგი ნიმუშაძე (a real person, not a sample), მარიამ ჩილინგარაშვილი (already). More to come from the owner.

## D-43 — The page „დეპარტამენტები“ lists only the employee's own departments
- Date: 2026-12-09. Status: accepted (owner, in chat: „პროექტებში ... მხოლოდ ის დეპარტამენტები უნდა უჩანდეთ, სადაც არიან გაწევრიანებული“; creating a task for any department stays).
- Standard checked: record rules - the board must stay readable for everyone (D-23, the task's field „დეპარტამენტი“
  lists only readable boards), so a rule cannot hide it from the page; the action domain cannot read user fields.
- Decision: `models/project_department_page.py` - with the context key `sh_dept_page` (both „დეპარტამენტები“ actions)
  `web_search_read` / `web_read_group` keep only the boards of `sh_see_department_all_ids` (D-42), and a board with no
  HR department (e.g. „კადრები“) when the user sees one of its tasks. Project administrators and „ყველა დავალებას
  ხედავს“ see all. 19.0.1.215.0. 19.0.1.216.0: the page is also known by its domain (a browser that still held the
  old action sent no context key and kept showing all 52).
- Consequences: a task of another department where the employee takes part is found in „ჩემი დავალებები“ /
  „მთავარი დავალებები“, not through that department's card.

## D-44 — Resume goes back to the stage before the hold; button „განახლება“; hold history on the task
- Date: 2026-12-10. Status: accepted (owner, in chat: „button სახელად განახლება ... მიმდინარეში უნდა ჩავარდეს ... შეჩერებული იყო თარიღიც ... როდის დაბრუნდა“; mockup approved: „კი გააკეთე“).
- Standard checked: the stage bar can move a task out of „შეჩერებული“, but the old rule sent it to „ახალი“ (B-10) and the
  form showed nothing after a resume; the hold / resume events were already written (`sh.task.flow.event`) for the report.
- Decision: `models/task_hold.py` - a task leaving „შეჩერებული“ lands in „მიმდინარე“ (a project resume still brings its
  tasks back to „ახალი“, context `sh_resume_kind`); button „▶ განახლება“ (`action_sh_resume`) on a held task.
  `models/task_hold_history.py` - the form shows every hold (date, reason, who, resumed, by whom, days) and, until the
  task is closed, a green line „განახლდა ... · იდგა N დღე · განაახლა ...“. On the board a held card has a yellow band
  (19.0.1.219.0 - 220.0). 19.0.1.221.0.
  An HR request („კადრები“) held before the director's approval is resumed into „ახალი“ (`_sh_resume_kind`,
  steelhouse_hr_tasks 19.0.1.29.0), so the approval is not skipped.
  19.0.1.222.0: a main task whose steps are not all done is resumed into „ახალი“ too - it may be in
  „მიმდინარე“ only after its steps (the button gave „ჯერ ვერ მიიღება“ on ADM-0177).
  19.0.1.223.0 (owner: „იმ სტატუსზე დაბრუნდეს დავალება საიდანაც გადავიდა შეჩერებულზე“): a resume - the button,
  a stage click or a project resume - brings the task back to the stage it had before the hold
  (`sh_pre_hold_stage_id`; for older holds the history line „ეტაპი: X → შეჩერებული“; unknown -> „ახალი“). The two
  exceptions above stay (open steps, HR before approval -> „ახალი“).
  19.0.1.224.0 (owner: „ბიჯის ბარათზე გარედან უბრალოდ დაეწეროს განახლებული“): a step card says „▶ განახლებული“
  after a resume (`sh_resumed`), until it is held again or closed; steps already resumed got the mark on upgrade.
  19.0.1.225.0: the same mark on the step cards of the sequence diagram (`task_chain`, node `resumed`), next to the
  deadline; a play icon instead of the „▶“ character, which Edge drew as a blue emoji.
- Consequences: the earlier test 3 (resume -> „ახალი“) no longer holds; the task does not need „მიღება“ again.

## D-45 — Column „შეჩერებული“ on the boards and in „ჩემი დავალებები“
- Date: 2026-12-11. Status: accepted (owner, in chat: „შეჩერებულია ეტაპი არ გვაქ ამ ფაიფლაინში ... რო შეაჩერებენ მთავარ
  დავალებას გადავარდეს ... ასევე „ჩემი დავალებები“ მანდაც“; for „ჩემი დავალებები“ chose: add it to the personal columns).
- Standard checked: the boards are grouped by `sh_phase` (task_phase.py), where a held task was in „მუშავდება“;
  „ჩემი დავალებები“ is grouped by Odoo's personal stages (per user: შემოსულები, დღეს, ეს კვირა ...), which know
  nothing about the task's stage.
- Decision: `sh_phase` gets the value `hold` („შეჩერებული“, after „მუშავდება“, always shown); a card dropped there
  opens the hold dialog (reason), a card dropped out of it is a resume. `models/task_personal_hold.py` - every user
  gets the personal column „შეჩერებული“ (`sh_personal_hold`); a held task moves there for its assignees and goes
  back to the personal column it was in when it leaves „შეჩერებული“; it can't be dragged into / out of it by hand.
  On upgrade the held tasks move there. 19.0.1.227.0.
- Consequences: every board grouped by `sh_phase` (departments, მთავარი დავალებები, ⟳ განმეორებადი) has five columns.

## D-46 — An employee sees his own wage in „ჩემი პროფილი“
- Date: 2026-12-12. Status: accepted (owner, in chat: „კი თანამშრომელსა საკუთარი ხელფასი დაინახოს“).
- Standard checked: the wage is `hr.version.wage` with `groups="hr.group_hr_manager"`; `hr.version` has no access
  row for plain users; the profile form (`hr.res_users_view_form_preferences`) and `SELF_READABLE_FIELDS` have no
  wage; no setting shows it. Giving employees an HR group would show everyone's cards and wages (undone on 2026-12-09).
- Decision: `steelhouse_hr/models/user_own_wage.py` - computed, not stored `res.users.sh_own_wage` (+ currency)
  read with sudo from the user's current version only for the user himself (or an HR administrator); shown read-only
  in „ჩემი პროფილი“ → „პირადი“ → „ხელფასი“. 19.0.1.75.0.
- Consequences: empty until HR fills the wage on the card (on 2026-12-12 no employee had one); a colleague's profile
  never shows it.

## D-47 — „თანამშრომლები → დეპარტამენტები“ shows every department to every employee
- Date: 2026-12-15. Status: accepted (owner, in chat: „თანამშრომლების აპლიკაციაში უნდა ვხედავდე მთელ დეპარტამენტს
  მიუხედავად იმისა თანამშრომელი რომელ დეპარტამენტშია ... მხოლოდ დათვალიერება ხდება“).
- Standard checked: the action `hr.hr_department_kanban_action` has the domain `has_read_access = True`; Odoo 19's
  `_search_has_read_access` lets a user without HR rights see only the departments he manages (and their children).
  Since HR rights were kept for HR only (2026-12-09) a head saw only his unit and others an empty page. Changing the
  action's domain by configuration is reset by any upgrade of `hr`; giving HR rights shows everyone's cards.
- Decision: `steelhouse_hr/models/department_page.py` - for internal users `has_read_access` matches every department
  (the standard access row already lets them read departments; the company rule still applies; editing still needs
  HR rights). Task boards (D-43) unchanged. 19.0.1.76.0.
- Consequences: the page lists the whole structure for everyone; nothing else in the Employees app changes.
