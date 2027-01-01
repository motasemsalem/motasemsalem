# sched.sh <film> <DD>: schedule at 21:00, commit, push
set -e; cd "$(dirname "$0")/../.."; python3 scripts/pipeline/sched.py reel-$1 $2
git add -A . && git commit -qm "$1 film scheduled for $2 January

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01ARBgEiJr3sW1jN9hQNe2Sr" && git push -q origin HEAD:claude/company-motion-graphics-video-fp6kq7; git status -sb | head -2
