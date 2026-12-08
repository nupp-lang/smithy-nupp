# Agent instructions

Use a task worktree. Preserve other work and active sessions. Commit as the
owner's normal Git identity with a short imperative message and no added
attribution. Name the remote and branch in every push, and never rebase or
force push: merge the base into a branch instead. Land PRs by squash merge
once `Smithy Nupp` and `review` pass. Keep a PR a draft until it
is ready, because CI runs only on ready PRs.

## Avoozl settings

Work-loop sessions merge the base into a branch and never rebase or force
push it.

- `STALE_HOURS`: 6
- `CHUNK_MAX`: 8
- `LENS_CHECKS`: ci
- `SMALL_PR_LINES`: 200
- `SPEC_PR`: auto
- `BOARD`: off

A key or a section that is missing takes the default shown here. A value
from a session's seed wins over this file.

Timing probe.
