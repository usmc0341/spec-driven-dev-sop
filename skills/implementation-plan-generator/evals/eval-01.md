---
name: Every task has a verification step
description: All tasks in both example outputs include a verification step with a runnable command
---

## Test

Parse both `examples/output-a.md` and `examples/output-b.md` and examine every checkbox task.

## Pass Criteria

- [ ] Every task in output-a.md has a "Verification" or "Verify" section with a specific command
- [ ] Every task in output-b.md has a "Verification" or "Verify" section with a specific command
- [ ] Every verification step includes expected output (not just the command)
- [ ] Count of tasks without verification steps = 0 across both outputs
