# Plan: write the Software factory spec and plan (#3181)

> **Fable is unavailable and excluded.** No step assumes it. Planned under Goal 2 (#3253).

| | |
|---|---|
| Issue | #3181 |
| Primary milestone | Software factory |
| Secondary milestones | Scale (#2356 mirrors this spec) |
| Milestone flag | `milestone-forward`, blocked by 1.0 Come as you are. A trial runs now, before the spec; the releases (1.1, 1.2, …) follow 1.0. |
| Track | `duet`. No cluster access needed: writing a spec and plan needs no cluster (Goal 1). |
| Planned by | Claude Code, Opus 5.5: decomposition, drafting, format check and approval recommendation |
| ready-for-factory | **yes** |
| ready-for-build | **yes**: the deliverable is the intent, spec and plan; no code |
| Sign-off | @paruff: pending |

## Objective

`docs/ai-sdlc/software-factory/` holds an owner-approved intent, spec and plan that package the loop Fawkes runs on itself for an adopting team: intent → spec → plan in `docs/ai-sdlc/`, issues routed to agents by label and Project #7 status, agent PRs behind CI gates and human review, DORA measured on the result. A team gets it the way it gets a golden path.

## Fixed inputs (owner, 2026-12-16)

- Software factory comes right after 1.0 and before Scale.
- Each feature or value function is its own minor release (1.1, 1.2, …) with its own criteria; the spec lists them in order.
- #3129 (AI-assisted delivery golden path, prompt to production) is the first deliverable; #1156 (gen_ai telemetry) is a prerequisite.

## Trial before the spec (owner, 2026-12-24)

Ten small changes on `python-fawkes-path`, run now beside 0.5, before task 2 starts. It asks
one question: do changes an agent makes get through the existing gates to staging without a
person fixing the code? It isn't a release and builds no factory component.

**The loop, using only what exists:** an issue with acceptance criteria → an agent opens a
pull request → CI gates → a person reviews and approves → the Tekton golden path deploys to
staging. Production is out: no production promotion PR from a trial change is merged.

**Which changes:** ten real issues, each under a day of work, picked before the first one
runs and not swapped afterwards. No change to a gate, a secret or the pipeline itself.

**Before starting,** the owner writes down how many of the ten they expect to reach staging.

**One record per change,** in `docs/ai-sdlc/software-factory/trial.md`:

| Field | What goes in it |
|---|---|
| Change | Issue and pull request |
| Who did what | Agent and model, who approved |
| Time | Issue ready, PR opened, approved, running in staging |
| Cost | Tokens or money, if the tool reports it; otherwise "not known" |
| Gates | Which failed, and whether the agent or a person fixed it |
| Result | Reached staging or not, and anything undone within two weeks |

**Decide at ten:**

- At least 7 reach staging with no person fixing the code, and none is undone: write the
  spec, starting from what the records show.
- Fewer, or any undone: fix the most common cause and run ten more, or stop.

Seven is the owner's bar to confirm, not a benchmark. Ten changes can show that the loop
breaks; they can't prove that it is reliable.

## Tasks

| # | Task | Effort | Executor | Depends on |
|---|---|---|---|---|
| 0 | The trial above: ten changes to staging, one record each | M | Agent makes the changes; @paruff picks, reviews and approves | @paruff picks the ten |
| 1 | Inventory what exists: `sdlc:*` skills, `.agents/skills/`, routing labels, the board rules, the write-scope guard (#3182), review model (#3183), pr-size and artifact-chain gates, DORA rules | M | Claude Sonnet (Duet) | — |
| 2 | `intent.md`: who (an adopting platform team), the job, why after 1.0, goals and non-goals | S | Claude Opus (Duet) | 0, 1 |
| 3 | `spec.md`: one numbered section per minor release starting 1.1 = #3129, each with binary criteria naming its evidence; #1156 as prerequisite; the factory loop (spec queue, workers, checks, merge gate) as a template | L | Claude Opus (Duet) | 2, owner approves intent |
| 4 | `plan.md` rewrite into batches per release, with a Verification Strategy | M | Claude Sonnet (Duet) | 3 |
| 5 | One `goal` issue per later release in the Software factory milestone, linked from the plan | S | Claude Haiku (Duet) | 4 |

## Acceptance criteria

1. Intent, spec and plan are merged and approved by the owner. Test: approval on each PR.
2. The spec places #3129 as release 1.1 and #1156 as its prerequisite. Test: reviewer check against the spec text.
3. Every release after 1.1 has a `goal` issue in the Software factory milestone. Test: `gh issue list --milestone "Software factory" --label goal` matches the spec's list.

## Verification Strategy

Docs build (`mkdocs build --strict`), owner approval on each artifact, and the issue-list comparison in criterion 3. Dry run only.

The trial is checked from its records: each links a merged pull request and the staging sync that ran it. A row without both links counts as not reached.

## Factory spec block

- **Spec.** Objective, fixed inputs and tasks above. Scenario: an adopting team reads the spec and can name the first factory release it would install and what proves it works. Out of scope: building any factory component; changing this repo's own gates.
- **Acceptance criteria.** 1 to 3 above.
- **Queue entry.** Project #7 "Ready for agent", label `claude-code`, P2.
- **Worker constraint.** Three PRs (intent, spec, plan), each under 400 lines, in order; the spec PR starts after the intent is approved.
- **Automated checks.** pre-commit, `ci-commit-lint.yml`, pr-size, docs build. A worker could write criteria that cannot fail; the reviewer rejects any criterion without named evidence.
- **Merge gate.** Human reviewer (@paruff); no self-merge; never auto-merge.
- **Out-of-scope guard.** Only `docs/ai-sdlc/software-factory/` and new issues. Never `.github/`, `.agents/`, `.claude/` settings, `AGENTS.md`.
