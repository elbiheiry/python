from pydantic import BaseModel, ConfigDict, StrictStr, field_validator
from pydantic import Field, ValidationInfo

from models import user


def name_contains_number(name: str) -> None:
    if any(char.isdigit() for char in name):
        raise ValueError("Name cannot contain numbers")

class PostResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: StrictStr
    content: StrictStr
    user : user.UserResponse


class PostCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True , str_strip_whitespace=True)

    title: StrictStr = Field(min_length=3 , max_length=100)
    content: StrictStr = Field(min_length=3)
    user_id: int = Field(gt=0)

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        name_contains_number(value)
        return value

    @field_validator("user_id")
    @classmethod
    def validate_user_id_exists(cls, value: int , info : ValidationInfo) -> int:
        if info.context and "user_repository" in info.context:
            user_repository = info.context["user_repository"]
            if not user_repository.exists(value):
                raise ValueError("User ID does not exist")
        return value

class PostUpdate(BaseModel):
    model_config = ConfigDict(from_attributes=True , str_strip_whitespace=True)

    title: StrictStr = Field(min_length=3 , max_length=100)
    content: StrictStr = Field(min_length=3)

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        name_contains_number(value)
        return value
