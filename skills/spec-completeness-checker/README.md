# Spec Completeness Checker

## When to Use

- Before starting downstream work from a PRD or SRS.
- At implementation-readiness gates.
- When an SRS is about to be authored from a PRD, to confirm the PRD is complete first.
- Whenever someone asks "is this spec ready?" or "can we start implementation?"

## What to Provide as Input

- The full document text of the PRD or SRS.
- The document type (PRD or SRS). If the document is ambiguous or blends both types, clarify with the user before running the check.

## How to Interpret Output

- **PASSED** — The item meets the gate. No action needed.
- **FAILED** — The item does not meet the gate and must be fixed before proceeding. Each failure includes the specific gate, the exact location in the document, a description of what is missing, and a suggestion for how to fix it.
- **WARNINGS** — The item technically passes but is weak or ambiguous. Warnings do not block progression but are worth addressing.
- **Summary line** — `X passed / Y failed / Z warnings` followed by a verdict:
  - `READY TO PROCEED` — all gates passed, work can begin.
  - `REVISIONS REQUIRED` — one or more failures exist, the document must be revised.

## What to Do With Failures

1. Read each failure entry carefully — it identifies the specific gate, the location in the document, and what is missing.
2. Apply the suggested fix provided with each failure.
3. Re-run the Spec Completeness Checker after making revisions to confirm all gates now pass.
4. Do not begin downstream work until the verdict is `READY TO PROCEED`.

## Common Edge Cases

- **Ambiguous document type** — A document that is part PRD and part SRS cannot be validated cleanly against either checklist. Ask the user to clarify which type the document is, or split it into separate PRD and SRS documents.
- **Unconventional section names** — Documents that do not follow standard section naming conventions may need manual mapping. The checker looks for specific content, not specific headings, but unusual structures may cause items to be flagged incorrectly.
- **Very short documents** — Minimal specs will likely produce many failures. This is expected and indicates the document needs expansion before it is implementation-ready.
