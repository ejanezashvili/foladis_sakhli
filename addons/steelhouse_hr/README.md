<!-- last-synced: 2026-12-08, commit: 3337e7d -->
# steelhouse_hr

Company structure and time off for ფოლადის სახლი on Odoo 19.0 Community: several equal heads of a department, org chart and hierarchy views, time off with deputies, approval order, balance per quarter and a report.
Installed on the live server, version 19.0.1.72.0.

## Dependencies
`hr`, `hr_org_chart`, `web_hierarchy`, `hr_holidays`, `mail`.

## Install / upgrade
Same steps as `steelhouse_task_flow` (backup, copy, `-u steelhouse_hr --stop-after-init`, clean log, start). Upgrade this module before `steelhouse_task_flow`, which depends on it.

## Configuration
- Heads: Employees → Departments, field „ხელმძღვანელები“ (`manager_ids`).
- Structure data: `deploy/setup_structure*.py` (Odoo shell).
- Public holidays: `deploy/holidays_2026.py`.
- Groups: none of its own; time off officers are `hr_holidays.group_hr_holidays_user`.
- Scheduled jobs: `cron_sync_leave_approvals` (hourly), `cron_quarter_allocations` (daily), `cron_mandatory_days_monthly` (daily).
- Record rules: `rule_leave_balance_own`, `rule_leave_balance_officer`, `rule_hr_leave_co_head`, `rule_hr_leave_allocation_co_head_read`, `rule_hr_leave_deputy_read`, `rule_hr_leave_approver`, `rule_hr_leave_allocation_approver_read` (D-16).
- Quarters a year ahead (D-35, 19.0.1.72.0): the daily job gives the current quarter and the next ones starting within a year (at most 4; a current quarter given by hand counts); a request takes the days of its own quarter, a request across two quarters is split (standard); the balance report splits it the same way.
- First approvers by hand (D-22, 19.0.1.69.0): the card's „შვებულების დამმტკიცებლები“ (`sh_leave_approver_ids`) - when HR fills it, exactly these people approve first (all of them), then the type's responsible; only the director's assistant there = one approval; empty = chart rules. 19.0.1.70.0: read-only „ახლა ამტკიცებს“ (`sh_leave_approval_path`) shows the result; Odoo's `hr_responsible_id` and `leave_manager_id` are hidden on the card.
- Time off report (`sh.leave.report`): cuts by month / type / status and „სიით“ (D-28, 71: first name, last name, position, period, status, the direct head's approval; the name is split at the first space).
- Approvers (data, not code): second level = the type's „პასუხისმგებელი“ (`responsible_ids`), first level for people outside the chart heads = the card's „შვებულების დამმტკიცებელი“; since 2026-11-27 მარიამ ჩილინგარაშვილი for both (ზეზვა removed).

## Known limitations
- No automated tests.
- Overrides two routes of the `hr_org_chart` controller - re-check after an Odoo update.
- `hr.leave` / `hr.leave.allocation` `create` flushes for OCA `auditlog` (D-15) - re-check after an `auditlog` update.
- UI strings are Georgian in the source.

## Docs
`../../README.md` (change log), `../../Docs/SPEC.md`, user manual `../../Docs/შვებულების მოდული - სახელმძღვანელო.docx` (+ pdf).
