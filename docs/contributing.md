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
git commit -m "feat(scope): description of your change"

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

## Working Together

People and AI agents share one board,
[Project #7](https://github.com/users/paruff/projects/7), under
[the board rules](https://github.com/paruff/uFawkes.dev/blob/main/docs/ai-sdlc/suite-release/plan.md#the-board-statuses-gates-and-moves).
Status lives on the board only: don't add status labels or ✅ marks to plans.

### Ready: when you may pick up an issue

An issue is ready when it:

- has acceptance criteria you can answer yes or no
- links the plan it traces to (`docs/ai-sdlc/<feature>/plan.md`)
- isn't blocked, so `gh issue list --search "is:open is:blocked"` doesn't list it
- has no assignee, or you are the assignee

If one of these is missing, ask in the issue before you start.

### Claiming an issue

1. Assign yourself: `gh issue edit <number> --add-assignee @me`.
2. Move the card to _In Progress_: `scripts/board-sync.sh claim <issue-url>`.

An issue assigned to someone else is theirs: ask in the issue before touching it.
An _In Progress_ issue with no commit or comment for 7 days goes back to _Ready for agent_.

### Blocked issues

The board has no _Blocked_ status. Link the blocker natively instead:

```bash
scripts/board-sync.sh blocked <issue-url> <blocker-issue-url>
```

The script links the blocker and moves the card back to _Backlog_. You can also add
the link from the **Relationships** section of the issue sidebar. The issue is
unblocked when every blocker closes, so nobody has to remember to move it.

### Waiting on a person

_Needs human_ means the item waits on a person. The **Gate** field says what it waits
for (intent, spec, plan, PR review, merge/release) and the **assignee** says who.
When you hand an item to someone else, reassign it to them.
`scripts/board-sync.sh waiting-on-me` lists the items waiting on you. Raise a question
only the owner can answer as an issue, using the **Decision for the owner** template.

### Done: when a pull request may merge

- The PR body follows the
  [template](https://github.com/paruff/fawkes/blob/main/.github/PULL_REQUEST_TEMPLATE.md),
  says `Closes paruff/fawkes#<number>`, and declares which parts were AI-generated.
- Every commit matches `type(scope): description` ([PR standard](PR_STANDARD.md)).
- Required checks are green.
- Someone other than the author approved it. A new push dismisses earlier approvals.
- The diff is under 400 lines, or a human applied `large-pr-approved`.
- Docs that describe changed behaviour are updated in the same PR.
- Reviewers apply [REVIEW.md](https://github.com/paruff/fawkes/blob/main/REVIEW.md).

When the PR is up, move its issue to _Needs human_ with Gate _PR review_
(`scripts/board-sync.sh pr-ready <issue-url>`). The board sets _Done_ when it merges.
The owner can bypass the review requirement, for example to merge agent PRs while
you're away. Contributors can't.

## Getting Help

- Create an issue on GitHub
- Join our community discussions
- Review existing documentation

[View Style Guide](style-guide.md){ .md-button }
[GitHub Repository](https://github.com/paruff/fawkes){ .md-button }
