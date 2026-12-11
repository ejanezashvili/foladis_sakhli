"""Claude Code hook (PostToolUse, Bash): after a `git commit` that changes what users see in a steelhouse module
(views, static, models, wizard, data) but not the user manuals, tell Claude to remind the user to update the manual.
Owner's rule 2026-12-11, see CLAUDE.md -> Workflow -> User manual."""
import json
import subprocess
import sys

try:
    cmd = json.load(sys.stdin).get('tool_input', {}).get('command', '')
except Exception:
    sys.exit(0)
if 'git commit' not in cmd:
    sys.exit(0)

files = subprocess.run(['git', '-c', 'core.quotepath=off', 'show', '--name-only', '--format=', 'HEAD'],
                       capture_output=True, text=True, encoding='utf-8').stdout.splitlines()
ui = [f for f in files if f.startswith('addons/steelhouse_')
      and any(f'/{d}/' in f for d in ('views', 'static', 'models', 'wizard', 'wizards', 'data'))]
manual = [f for f in files if f.startswith('Docs/სახელმძღვანელო/')]
if ui and not manual:
    sys.stderr.write(
        'MANUAL REMINDER: this commit changes what users see (%s) but no user manual in Docs/სახელმძღვანელო/. '
        'Tell the user in Georgian, in your reply: „ეს ცვლილება სახელმძღვანელოშიც უნდა აისახოს - '
        'დავამატო მანუალში და კურსის PDF-ში?“ and say which manual and chapter it touches. '
        'Rule: CLAUDE.md -> Workflow -> User manual.' % ', '.join(ui[:5]))
    sys.exit(2)
sys.exit(0)
