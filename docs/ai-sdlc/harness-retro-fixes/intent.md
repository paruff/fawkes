# Intent: fix the harness gaps found in the 2026-12-21 retrospective

**Who:** the owner and any agent working in this repo. **Job:** run checks and cluster commands
without false alarms or wrong-cluster writes. **Why now:** a long session hit the same four gaps
repeatedly, one of which wrote to the wrong cluster.

**Goals:** the SessionStart doctor and preflight find tools in `.venv/bin` and `~/.local/bin`; one
wrapper pins a command to one cluster or refuses; read-only commands stop prompting; the
post-merge routine is a command; the zsh and plan-row lessons are written down.

**Non-goals:** new hooks, new MCP servers, any change to what the gates enforce.
