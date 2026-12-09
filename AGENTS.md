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

A key or a section that is missing takes the default shown here. A value
from a session's seed wins over this file.

## SDK rewrites

Each SDK rewrite is a spec under `specs/todo/sdk-rewrite/` with its
reports in `rewrites/<ns>/`. A task of one follows these rules on top
of its acceptance:

- Read `rewrites/<ns>/assignment.md` first. It pins the rewrite
  guide's commit, the legacy SDK commit, the platform floor and the
  authorizations. Read the guide's `skills/rewrite-sdk/SKILL.md` and the
  task's section of `skills/rewrite-sdk/references/stages.md` at that
  commit. The rewrite guide is the checkout that the `REWRITE_GUIDE` environment
  variable names; read each guide file at the pinned commit with
  `git -C "$REWRITE_GUIDE" show <commit>:<path>`. Without it, stop and
  say so: never guess the guide's location.
- Stay inside the task's acceptance. A design gap, or work outside the
  task, is a proposed edit to the spec that owns it, as Avoozl's
  `rules.md` says under "Sort a follow-up first", never a decision in the
  PR.
- A small fix that no task covers and that changes no spec's design goes
  on a `fix/<slug>` branch, as Avoozl's `rules.md` says under "No-issue
  fixes". Every PR whose branch starts with `fix/` is held to that bar,
  so name any other branch otherwise.
- Never run live AWS calls or cost-bearing benchmarks, use developer
  credentials, or publish unless `assignment.md` authorizes it.
- Before a spec or report PR is ready, run the `rewrite-docs` check:
  `python3 .github/rewrite/check_rewrite_docs.py rewrites --specs specs`.
- A design spec PR carries the public surface it designs as stub source,
  in the files its `## Files` table lands with the spec, with bodies that
  only fail with `unimplemented: <task-id>`, and any test model as a
  `.smithy` file. Before it is ready, build the stubs and validate the
  models with its `## Commands`, and quote their output in the PR body.
- A code PR replaces the stub bodies its task names and keeps each stub
  signature; a signature change takes a spec revision first.
- Before a code PR is ready, run the pre-ready checks the architecture's
  `## Quality gates` section lists, with the oracle cases the task names.
  On a failure, take only its failing lines, fix its cause and run them
  again, at most 10 times. Then stop: keep the PR in draft and post a
  stop comment quoting the last failing output.
- Generated code changes through its generator, never by hand, and
  fixtures are generated from the model.
- Never change a test, expectation, threshold, fixture or oracle pass list
  just to pass, and never edit the `rewrite-docs` check or its workflow to
  silence it.
