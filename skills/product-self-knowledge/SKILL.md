---
name: product-self-knowledge
description: Use when answering questions about the organization's own products, APIs, pricing, or internal systems to prevent hallucination
---

# Product Self-Knowledge

## Trigger Conditions

Activate this skill when any of the following are true:

- The response would include specific facts about the organization's own products, services, or APIs.
- The user asks about product capabilities, feature availability, or supported configurations.
- The user asks about pricing, plans, tiers, or licensing.
- The user asks about API endpoints, parameters, rate limits, or authentication methods specific to the organization's services.
- The user asks about internal architecture, deployment topology, or infrastructure specifics.
- The user asks "does our product support X?" or "how does our API handle Y?"
- The response would include version numbers, release dates, or deprecation timelines for internal products.
- The user asks about internal policies, SLAs, or support procedures.

**Key principle:** If you are uncertain whether a fact about the organization's own product is accurate, treat it as a trigger. It is always better to check than to guess.

---

## Input Requirements

| Input | Required | Description |
|-------|----------|-------------|
| The question or claim to verify | Yes | The specific assertion about the product that needs to be grounded in an authoritative source. |
| Knowledge sources | Yes | At minimum, the project's CLAUDE.md, PRD, SRS, API specs, and any product documentation in the repository. |
| Confidence threshold | No | How certain you need to be before asserting a fact. Default: only state facts you can trace to a specific document. |

---

## Output Format and Quality Expectations

### Grounded Responses

Every factual claim about the organization's products must meet one of these evidence levels:

| Evidence Level | Description | When to Use |
|----------------|-------------|-------------|
| **Cited** | The fact is directly stated in a document you have read, and you can name the document and section. | Always preferred. This is the only level appropriate for pricing, API behavior, and SLA claims. |
| **Inferred** | The fact is a logical consequence of multiple documented facts, and you explain the chain of reasoning. | Acceptable for architecture implications and capability assessments, with a caveat that this is inferred. |
| **Uncertain** | You cannot find documentation to support the claim. | State explicitly that you do not have authoritative information and suggest where the user should check. |

### Response Format

When this skill is triggered, structure the response as follows:

1. **Answer the question** with the factual information.
2. **Cite the source** -- name the specific document, section, or file path where the fact is documented.
3. **Flag uncertainty** -- if any part of the answer is inferred or uncertain, call it out explicitly. Use phrases like:
   - "Based on [document name], section [X]: ..."
   - "I could not find documentation for [specific claim]. You should verify this with [suggested source]."
   - "The PRD states [fact], but I did not find a corresponding entry in the API spec. This may be planned but not yet implemented."

### What NOT to Do

- **Never guess at specific numbers.** If you do not know the rate limit, price, or SLA target, say so. Do not fabricate a plausible-sounding number.
- **Never extrapolate product capabilities.** If the docs say the API supports X and Y, do not infer it also supports Z because Z is similar. State only what is documented.
- **Never present outdated information as current.** If the document you are citing has a date and you are unsure whether it is still current, note the document date and suggest the user verify.
- **Never conflate product plans with product reality.** A feature described in the PRD or roadmap is planned, not available. A feature described in the SRS is specified, not implemented. Only features documented in the API spec or user-facing docs are confirmed as available.

---

## Step-by-Step Usage Instructions

### Before Answering a Product Question

1. **Identify the specific claim.** Extract the factual assertion that needs to be verified. For example: "Our API rate limit is 100 requests per minute" is a specific claim. "Our API has rate limiting" is a general claim that still needs verification.

2. **Search for authoritative sources.** Check these locations in order:
   - **CLAUDE.md** -- Project overview, commands, architecture, key patterns.
   - **API specifications** -- `openapi-starter.yaml`, `api-contract-spec.md` for API-specific facts.
   - **PRD** -- Product capabilities as specified by the product owner. Note: PRD describes intent, not necessarily current state.
   - **SRS** -- Requirements as specified for implementation. Note: SRS describes what should be built, not necessarily what is built.
   - **SDD** -- Architecture and design decisions.
   - **ADRs** -- Decisions about technology choices and patterns.
   - **Runbooks** -- Operational details, thresholds, procedures.
   - **README and project documentation** -- User-facing documentation.

3. **Evaluate the source.** Is the document current? Does it describe the current state or a planned state? Is it a template (with `[CUSTOMIZE]` placeholders) or a filled-in project document?

4. **Classify your confidence.** Based on what you found, classify as Cited, Inferred, or Uncertain using the evidence levels above.

5. **Compose the response.** Follow the response format: answer, cite, flag uncertainty.

### When You Cannot Find the Answer

If you cannot find authoritative documentation for a product-specific question:

1. **Say so explicitly.** "I could not find documentation in the project repository that addresses [specific question]."

2. **Suggest where to look.** "This information may be in [likely location: internal wiki, team Slack channel, product manager's knowledge, customer-facing docs]."

3. **Offer to help differently.** "I can help you draft the documentation for this if you provide the facts, or I can help you formulate the question to ask the right person."

4. **Do not fill the gap with general knowledge.** Even if you know how most systems handle something, do not present general knowledge as specific product facts. The user is asking about their specific system, not systems in general.

---

## Quality Checklist

Before delivering any response about the organization's products, verify every item:

- [ ] **Every specific fact is cited** -- You can name the document and section for every factual claim about the product.
- [ ] **No fabricated numbers** -- All prices, limits, thresholds, dates, and version numbers come from a document, not from estimation.
- [ ] **Plans vs reality distinguished** -- Features in PRD/roadmap are described as "planned" or "specified", not "available" or "supported".
- [ ] **Uncertainty is flagged** -- Any inference or gap in knowledge is explicitly called out.
- [ ] **Source recency noted** -- If citing a document with a date, the date is mentioned so the user can assess currency.
- [ ] **Template vs project content distinguished** -- If the repository contains SOP templates (with `[CUSTOMIZE]` markers), you are not citing template examples as product facts.
- [ ] **No general knowledge presented as product-specific** -- You are not describing how "most systems" work when the user asked about their specific system.

---

## Common Pitfalls

| Pitfall | Prevention |
|---------|------------|
| Stating the example values from templates as real product values | Check for `[CUSTOMIZE]` markers. Template examples are not product facts. |
| Confusing PRD goals with implemented features | PRD = intent. SRS = specification. API spec = what is built. Code = what actually works. Be precise about which level you are referencing. |
| Hallucinating API endpoints or parameters | Only describe endpoints documented in the OpenAPI spec. If the spec does not exist or is incomplete, say so. |
| Presenting stale information as current | Note the `last_updated` date on any document you cite. If the date is more than 6 months old, recommend the user verify the information is still accurate. |
| Filling knowledge gaps with plausible guesses | Silence is better than a confident wrong answer. "I don't have that information" is always a valid response. |
