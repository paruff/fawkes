---
title: Contributing to Fawkes
description: Guidelines for contributing to the Fawkes Internal Developer Platform
---

# Contributing to Fawkes

Thank you for your interest in contributing to Fawkes! This guide will help you get started with contributing to the project.

## Development Workflow

### 1. Trunk-Based Development

We follow trunk-based development practices:

```bash
# Clone the repository
git clone https://github.com/paruff/fawkes.git
cd fawkes

# Create a feature branch
git checkout -b feature/your-feature-name

# Make your changes
# Commit frequently with clear messages
git add .
git commit -m "feat: description of your change"

# Push your changes
git push origin feature/your-feature-name
```

### 2. Development Guidelines

| Guideline                                                          | Description                    |
| ------------------------------------------------------------------ | ------------------------------ |
| ![](assets/images/icons/git.png){ width="24" } **Branch Lifetime** | Merge within 24 hours          |
| ![](assets/images/icons/test.png){ width="24" } **Testing**        | Include tests with all changes |
| ![](assets/images/icons/docs.png){ width="24" } **Documentation**  | Update relevant docs           |
| ![](assets/images/icons/ci.png){ width="24" } **CI/CD**            | Ensure all checks pass         |

### 3. Code Quality Standards

All contributions must meet our code quality standards:

```bash
# One-time setup: Install pre-commit hooks
make pre-commit-setup

# Before committing: Run linters
make lint

# Pre-commit will automatically run on git commit
```

**All code must**:

- Pass automated linting (Bash, Python, Go, YAML, JSON, Markdown, Terraform)
- Pass security scanning (secrets detection, SAST, container scanning)
- Follow language-specific style guides
- Include appropriate tests

📖 **See**: [CODING_STANDARDS.md](../CODING_STANDARDS.md) - Comprehensive guide with examples and FAQs for all languages

## Working on the Board

All work is tracked on [the suite board](https://github.com/orgs/uFawkes/projects/1). The board is the
only place status lives: no status labels, no checkmarks in plans. The full rules, shared by every
uFawkes repo, are in
[the board rules](https://github.com/paruff/uFawkes.dev/blob/main/docs/ai-sdlc/suite-release/plan.md#the-board-statuses-gates-and-moves);
this section is the short version for a person working here.

**Before you start:** the owner adds you to the suite board with write access, so you can move cards.
`gh` needs the `project` scope for the board commands below (`gh auth refresh -s project`).

| Status          | What it means for you                                                                |
| --------------- | ------------------------------------------------------------------------------------ |
| Backlog         | Not ready yet, its release is gated, or it waits on another issue                    |
| Ready for agent | Ready to take: it has a routing label, a plan link and an exit criterion             |
| In Progress     | Someone has claimed it                                                               |
| Needs human     | Waits on a person: a decision, a review, a merge, or work only a person can do       |
| Done            | Closed or merged. Set by the board's built-in workflows, never by hand               |

### Ready: picking something up

Take an item in **Ready for agent**, or the issue the owner points you at.
`./scripts/board-sync.sh next` lists the next one for a routing label (`ROUTING_LABEL`, default
`opencode`). Ask in the issue before taking one that is outside your area.

### Claiming

Claim before you write any code, so no one else picks the same item:

1. Assign the issue to yourself.
2. Move the card to **In Progress**: `./scripts/board-sync.sh claim <issue-url>`.
3. Branch, then open a PR whose body says `Closes paruff/fawkes#N`.

An In Progress item with no commit or comment for 7 days goes back to Ready for agent.

### Blocked

There is no Blocked status. When an item can't move until another issue lands, link the two with
GitHub's native **blocked by** relationship and put the card back in Backlog:

```bash
./scripts/board-sync.sh blocked <issue> <blocker> ["optional reason"]
```

Each issue is a URL or `owner/repo#N`. The link shows in the issue's Relationships panel; a reason,
if given, is posted as a comment. The card moves only after the link is made. When the blocker
closes, the owner moves the item back to Ready for agent.

### Waiting on a person

When the next step belongs to someone else, move the card to **Needs human**, set its **Gate**
(`intent`, `spec`, `plan`, `PR review` or `merge/release`; none means work only a person can do),
and assign the issue to the person it waits on. Assignment is how it reaches them.

- PR up for review: `./scripts/board-sync.sh pr-ready <issue-url>` (Needs human, Gate PR review).
- What waits on you: `./scripts/board-sync.sh waiting-on-me`.
- A question only the owner can answer is its own issue: title `Decision: …`, the
  "Decision for the owner" template, assigned to `paruff`.

Changes requested on your PR: move the card back to In Progress.

### Done

`main` needs one approving review and green required checks before a PR can merge; the owner
can bypass the review. A push after an approval dismisses it, so ask again after you push. The
owner reads every high-tier diff;
[CODEOWNERS](https://github.com/paruff/fawkes/blob/main/.github/CODEOWNERS) lists those paths
(infra, workflows, secrets, policies, RBAC). Once the PR merges and the issue closes, the board
sets **Done** by itself.

## Adding New Content

### Documentation

```markdown
---
title: Your Page Title
description: Brief description of the page content
---

# Your Page Title

Content goes here following the standard format:

- Use H2 (##) for main sections
- Use tables for structured information
- Include related links
```

### Implementation Patterns

When adding new patterns:

1. Create pattern file in `docs/patterns/`
2. Add to navigation in `mkdocs.yml`
3. Link from relevant capabilities
4. Include example implementations

### Tool Integration

When adding new tools:

1. Create tool doc in `docs/tools/`
2. Add to navigation in `mkdocs.yml`
3. Link from relevant patterns
4. Include configuration examples

## Testing Changes

```bash
# Install dependencies
pip install -r requirements.txt

# Run local development server
mkdocs serve

# Build documentation
mkdocs build
```

## Submitting Changes

1. **Create Issue**

   - Describe the problem or enhancement
   - Reference related DORA capabilities

2. **Submit Pull Request**

   - Reference the issue
   - Include clear description
   - Update documentation
   - Add tests if applicable

3. **Review Process**
   - One approving review required on `main` (see [Done](#done))
   - All checks must pass
   - Documentation updated

## Getting Help

- Create an issue on GitHub
- Join our community discussions
- Review existing documentation

[View Style Guide](style-guide.md){ .md-button }
[GitHub Repository](https://github.com/paruff/fawkes){ .md-button }
