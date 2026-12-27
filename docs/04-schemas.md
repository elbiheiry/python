# 04 — Validation Schemas & DTOs (`schemas/user.py`)

Source file: [schemas/user.py](../schemas/user.py)

**Schemas** use **Pydantic v2** to define:
1. What data clients are allowed to send and how it is validated (`UserCreate`, `UserUpdate`).
2. What data is returned in API responses (`UserResponse`).

(In Laravel, this corresponds to **FormRequest** for input and **API Resource** for output.)

---

## 1. Helper Validator (`name_contains_number`)

```python
def name_contains_number(name: str) -> None:
    if any(char.isdigit() for char in name):
        raise ValueError("Name cannot contain numbers")
```

- Iterates over each character in `name` using `char.isdigit()`.
- Raises `ValueError` if any digit is present (e.g. `"Mohamed123"`).
- Pydantic catches that `ValueError` and turns it into a `422` validation error formatted by `validation_exception_handler` in [main.py](../main.py).
- Extracted as a standalone helper so `UserCreate` and `UserUpdate` reuse the same rule without duplicating logic.

---

## 2. `UserCreate` (Input for `POST /users`)

```python
class UserCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: StrictStr = Field(min_length=3, max_length=100)
    email: EmailStr
    age: int = Field(ge=18, le=100)
    gender: Literal["male", "female"]

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        name_contains_number(value)
        return value
```

### Field & Option Breakdown

| Element | Purpose | Rejected Example |
|---|---|---|
| `ConfigDict(str_strip_whitespace=True)` | Automatically strips leading/trailing spaces before validation (e.g. `"  Ali  "` -> `"Ali"`) | `"   "` becomes `""`, failing `min_length=3` |
| `name: StrictStr` | Requires an actual JSON string (no implicit coercion from numbers/bools) | `12345` |
| `Field(min_length=3, max_length=100)` | Enforces length between 3 and 100 characters | `"Mo"` |
| `email: EmailStr` | Validates email format (requires `pydantic[email]`) | `"invalid-email"` |
| `age: int = Field(ge=18, le=100)` | `ge` = `>= 18`, `le` = `<= 100` | `15` or `150` |
| `gender: Literal["male", "female"]` | Restricts value strictly to those two literals | `"unknown"` or `"Male"` |
| `@field_validator("name")` | Custom validator executed after built-in field checks | `"Ali2"` |
| `@classmethod` | Required by Pydantic v2 because field validators run on the class `cls` | — |

> **Execution order:** `str_strip_whitespace=True` -> `StrictStr` + `min_length`/`max_length` -> `validate_name` -> `return value`.

---

## 3. `UserUpdate` (Input for `PUT /users/{user_id}`)

```python
class UserUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: StrictStr = Field(min_length=3, max_length=100)
    email: EmailStr
    age: int = Field(ge=18, le=100)
    gender: Literal["male", "female"]
    ...
```

- Currently identical to `UserCreate` because `PUT` performs a full replacement.
- Kept as a separate class so update rules can evolve independently (for example, introducing optional fields for partial updates) without affecting `POST /users`.

---

## 4. `UserResponse` (Output Schema)

```python
class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    age: int
    gender: Literal["male", "female"]
```

- **`ConfigDict(from_attributes=True)`** (formerly `orm_mode = True` in Pydantic v1):
  - Allows Pydantic to read values from SQLAlchemy model **attributes** (`user.id`, `user.name`, ...) rather than requiring a `dict`.
  - Lets `UserService` return ORM `User` objects directly while FastAPI serializes them safely into JSON.
- `email` is typed as `str` (instead of `EmailStr`) because stored records were already validated on input, avoiding unnecessary re-validation on output.

---

## Notes & Future Improvements
1. **DRY Refactor:** `UserCreate` and `UserUpdate` are currently identical. You could extract a shared `UserBase(BaseModel)` parent class so fields and `validate_name` live in one place.
2. **`exclude_unset=True` Observation:** `UserService.update_user` calls `user.model_dump(exclude_unset=True)`, though all fields in `UserUpdate` are currently required. `exclude_unset=True` becomes truly meaningful once you add optional fields (e.g. a `UserPatch` schema for `PATCH /users/{user_id}`).
3. **`phone` Column:** Exists in the `users` DB table and `User` model, but is not yet added to any schema in `schemas/user.py`.
