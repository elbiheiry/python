from pydantic import BaseModel, ConfigDict, Field, StrictStr, field_validator


def name_contains_number(name: str) -> None:
    if any(char.isdigit() for char in name):
        raise ValueError("Name cannot contain numbers")


class PostAuthor(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str


class PostResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: StrictStr
    content: StrictStr
    user: PostAuthor


class PostCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True, str_strip_whitespace=True)

    title: StrictStr = Field(min_length=3, max_length=100)
    content: StrictStr = Field(min_length=3)
    user_id: int = Field(gt=0)

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        name_contains_number(value)
        return value


class PostUpdate(BaseModel):
    model_config = ConfigDict(from_attributes=True, str_strip_whitespace=True)

    title: StrictStr | None = Field(default=None, min_length=3, max_length=100)
    content: StrictStr | None = Field(default=None, min_length=3)
    user_id: int | None = Field(default=None, gt=0)

    @field_validator("title", "content")
    @classmethod
    def validate_not_empty(cls, value: str | None) -> str | None:
        if value is not None and not value.strip():
            raise ValueError("Field cannot be empty")
        return value

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str | None) -> str | None:
        if value is not None:
            name_contains_number(value)
        return value
