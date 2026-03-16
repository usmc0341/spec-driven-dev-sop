# Anti-Pattern: exclude_none for Partial Updates

| Field          | Value                                              |
|----------------|----------------------------------------------------|
| **Title**      | Avoid exclude_none for Partial Updates             |
| **Owner**      | Engineering Lead                                   |
| **Author**     | SOP Working Group                                  |
| **Status**     | Active                                             |
| **Version**    | 1.0.0                                              |
| **Last Updated** | 2026-03-16                                       |
| **Purpose**    | Documents the anti-pattern of using `exclude_none=True` when serializing partial update (PATCH) payloads, explains why it prevents callers from clearing fields, and provides the correct approach using `exclude_unset=True`. |

---

## What It Looks Like

A PATCH endpoint accepts a Pydantic model for partial updates. The handler serializes the request body with `exclude_none=True` to determine which fields to update:

```python
class UserUpdate(BaseModel):
    display_name: str | None = None
    bio: str | None = None
    avatar_url: str | None = None

@router.patch("/users/{user_id}")
async def update_user(user_id: int, body: UserUpdate):
    # ANTI-PATTERN: exclude_none drops intentional nulls
    update_data = body.model_dump(exclude_none=True)
    await db.update_user(user_id, **update_data)
    return await db.get_user(user_id)
```

### The Bug

A caller wants to clear their bio (set it to null/empty):

```json
PATCH /users/123
{
    "bio": null
}
```

Expected: the `bio` field is set to `null` in the database.

Actual: `body.model_dump(exclude_none=True)` returns `{}` (an empty dictionary). The `bio` field is not updated. The caller's intent to clear the field is silently ignored.

The response returns the old `bio` value, and the caller has no way to clear it through the API.

---

## Why It Happens

1. **Conflating "not sent" with "null"** -- Developers use `None` in Python to represent two distinct concepts: "the caller did not include this field" and "the caller explicitly set this field to null." With `exclude_none=True`, both are treated identically (field is excluded from the update).
2. **Default Pydantic behavior** -- When a field has a default of `None`, Pydantic makes it optional. If the caller does not send the field, the model's attribute is `None`. If the caller sends `null`, the attribute is also `None`. Without distinguishing set from unset, the handler cannot tell them apart.
3. **Copy-paste from creation endpoints** -- POST (create) endpoints often use `exclude_none=True` because all required fields are present and optional fields default to null. The same serialization pattern is copied to PATCH endpoints without considering the semantic difference.

---

## Why It Matters

- **Callers cannot clear fields** -- Any field the API consumer sets to `null` (to clear a value, remove an avatar, unset a preference) is silently ignored. The consumer receives a success response but the field retains its old value.
- **Silent data integrity failure** -- The consumer believes the update succeeded (they received 200 OK) but the data is not what they intended. This is worse than an error because the consumer does not know to retry or report a bug.
- **Workaround proliferation** -- Consumers discover they cannot clear fields and invent workarounds: sending empty strings instead of null (breaking validation), calling a separate "clear" endpoint (API surface bloat), or using a sentinel value (fragile convention).
- **API contract violation** -- If the OpenAPI schema says a field is nullable, the API should accept null as a valid value. Silently ignoring null violates the published contract.

---

## Detection

### Code Review

Search for `exclude_none=True` in PATCH/PUT handler code:

```
grep -rn "exclude_none.*True" --include="*.py"
grep -rn "model_dump.*exclude_none" --include="*.py"
grep -rn "\.dict.*exclude_none" --include="*.py"
```

Any occurrence in a partial-update handler is a potential instance of this anti-pattern.

### Testing

Send a PATCH request that explicitly sets a currently-populated nullable field to `null`. Verify the field is actually set to `null` in the response and in the database. If it retains the old value, the anti-pattern is present.

---

## Fix: Use exclude_unset=True

Replace `exclude_none=True` with `exclude_unset=True`. Pydantic's `exclude_unset` distinguishes between fields the caller did not include (unset) and fields the caller explicitly set to `None` (set to null).

### Corrected Implementation

```python
class UserUpdate(BaseModel):
    display_name: str | None = None
    bio: str | None = None
    avatar_url: str | None = None

@router.patch("/users/{user_id}")
async def update_user(user_id: int, body: UserUpdate):
    # CORRECT: exclude_unset preserves intentional nulls
    update_data = body.model_dump(exclude_unset=True)
    await db.update_user(user_id, **update_data)
    return await db.get_user(user_id)
```

### Behavior Comparison

| Caller sends | `exclude_none=True` | `exclude_unset=True` |
|--------------|---------------------|----------------------|
| `{"bio": "Hello"}` | `{"bio": "Hello"}` | `{"bio": "Hello"}` |
| `{"bio": null}` | `{}` (bio dropped -- BUG) | `{"bio": None}` (bio set to null -- CORRECT) |
| `{}` (bio not sent) | `{}` (bio not updated) | `{}` (bio not updated) |

With `exclude_unset=True`:
- Fields not included in the request body are excluded from the update (correct PATCH semantics).
- Fields explicitly set to `null` are included in the update with a `None` value (the caller's intent is honored).

### Database Layer

Ensure the database update function handles `None` values correctly (sets the column to NULL rather than skipping it):

```python
async def update_user(user_id: int, **fields):
    if not fields:
        return  # Nothing to update
    set_clauses = [f"{col} = :{col}" for col in fields]
    query = f"UPDATE users SET {', '.join(set_clauses)} WHERE id = :user_id"
    await db.execute(query, {**fields, "user_id": user_id})
```

### ORM Consideration

If using SQLAlchemy or a similar ORM, ensure the ORM does not skip `None` assignments. Some ORM patterns treat `setattr(model, field, None)` differently from not setting the field at all. Verify with a test.

---

## Test Requirements

1. **Null sets to null** -- Create a user with `bio = "Hello"`. Send `PATCH /users/{id}` with `{"bio": null}`. Verify the response shows `bio: null`. Query the database and verify the `bio` column is NULL.
2. **Omitted field is not updated** -- Create a user with `bio = "Hello"`. Send `PATCH /users/{id}` with `{"display_name": "New Name"}` (bio not included). Verify the response shows `bio: "Hello"` (unchanged).
3. **Explicit value updates correctly** -- Create a user with `bio = "Hello"`. Send `PATCH /users/{id}` with `{"bio": "World"}`. Verify the response shows `bio: "World"`.
4. **Multiple fields with mixed intent** -- Create a user with `bio = "Hello"` and `avatar_url = "https://example.com/img.png"`. Send `PATCH /users/{id}` with `{"bio": null, "avatar_url": "https://example.com/new.png"}`. Verify `bio` is null and `avatar_url` is updated.
5. **Empty body is no-op** -- Send `PATCH /users/{id}` with `{}`. Verify no fields are modified.
6. **Contract validation** -- Verify the OpenAPI spec declares nullable fields as `nullable: true` (OpenAPI 3.0) or `type: ["string", "null"]` (OpenAPI 3.1), and that the implementation honors this declaration.

---

## Related Documents

- [Contract-First Pattern](../patterns/contract-first-pattern.md)
- [Testing Plan Checklist](../../checklists/testing-plan-checklist.md)
