---
name: delegate-opencode
description: Delegate bulky, easy-to-check work (codebase sweeps, long logs, drafts, trial fixes) to an OpenCode agent on another model via `opencode run`, so only its answer enters your context. Use when asked to delegate or offload to opencode, or when a task would read far more than its answer.
---

# Delegate to OpenCode

The delegate starts cold on another model: it sees only your brief and the repo. Its answer is a **lead**, never evidence.

## 1. Pick the work

Delegate when reading costs far more than checking: sweeping a codebase for call sites, digesting a long log, drafting boilerplate, trying a fix you can test. Keep in your own hands what you would have to redo to verify, design decisions, and anything touching secrets or production.

## 2. Write the brief

One self-contained message: goal, the paths to start from, the done criterion, and the answer shape: at most ~20 lines, each claim with `file:line` or the command it ran and its output, plus a final `UNSURE:` line for what it could not confirm.

## 3. Run

From the repo root, logging to scratch files and reading back only the answer:

```bash
LOG=${TMPDIR:-/tmp}/delegate-opencode/$(date +%s).jsonl; mkdir -p "${LOG%/*}"
OC() { OPENCODE_DISABLE_CLAUDE_CODE_PROMPT=1 opencode run --standalone --archived --format json "$@" < /dev/null 2> "$LOG.err" > "$LOG"; }
OC [-m provider/model] "<brief>"
grep '^{' "$LOG" | jq -r 'select(.type=="text").part.text'
```

- `OPENCODE_DISABLE_CLAUDE_CODE_PROMPT=1` with `--standalone` keeps the delegate off your own `CLAUDE.md` files, so it follows the brief instead of your agent's personal rules (tickets, wiki saves, pushes). The env var only reaches a private server, hence `--standalone`. Project `AGENTS.md` files still load.
- `< /dev/null` is required: without it `opencode run` waits on stdin forever.
- Runs take from seconds to many minutes; run long ones in the background and wait on the process.
- Empty answer: `grep -E '"type":"(retry|error)"' "$LOG" | tail -3` shows provider failures (capacity, auth). Retry later or pick another model with `-m`.
- Each `OC` call overwrites `$LOG`: read the answer before the next call.
- Follow-up on the same task: `SES=$(grep -m1 '^{' "$LOG" | jq -r .sessionID)`, then `OC -s "$SES" "<question>"` so it keeps its context instead of starting cold.

**Edits** add `-w --auto`: `-w` gives the delegate its own git worktree (detached HEAD, changes left uncommitted), and `--auto` approves every permission the config does not deny, so pair them always. The worktree path is on stderr:

```bash
WT=$(sed 's/\x1b\[[0-9;]*m//g' "$LOG.err" | sed -n 's/^worktree //p' | tr -d '\r')
test -n "$WT" || cat "$LOG.err"   # empty WT: no worktree was made; stop here
```

## 4. Check

- Re-run each check the answer reports before relaying or acting on it; open each cited `file:line`.
- Edits: stage everything so new files show, `git -C "$WT" add -A`, then read `git -C "$WT" diff --cached` in full, apply what you keep with `git -C "$WT" diff --cached --binary | git apply`, run the tests yourself, then `git worktree remove --force "$WT"`.

Done when every claim you pass on was confirmed by your own check, and every delegate worktree is removed.
