---
name: Test tasks precede implementation tasks
description: For every testable unit, a test-writing task appears before its implementation task
---

## Test

Parse both `examples/output-a.md` and `examples/output-b.md` and check task ordering within each chunk.

## Pass Criteria

- [ ] In output-a.md, for every implementation task creating a testable module, a test task for that module appears earlier in the same chunk or in a preceding chunk
- [ ] In output-b.md, the same ordering rule holds
- [ ] No implementation task for a testable unit appears without a corresponding test task
- [ ] The test task references the same module/component name as the implementation task
