---
name: File paths consistent with tech stack
description: No task references file paths inconsistent with the stated tech stack
---

## Test

Parse both outputs and check all file path references against the input tech stack.

## Pass Criteria

- [ ] All file paths in output-a.md use .py extension (Python FastAPI stack)
- [ ] All file paths in output-b.md use .py extension (Python FastAPI stack)
- [ ] Directory structure follows Python conventions (src/, tests/, etc.)
- [ ] No file paths reference frameworks or languages not in the stated tech stack
- [ ] Test file paths follow pytest conventions (test_*.py or *_test.py)
