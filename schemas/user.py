from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StrictStr, field_validator
from schemas.post import PostResponse


def name_contains_number(name: str) -> None:
    if any(char.isdigit() for char in name):
        raise ValueError("Name cannot contain numbers")

class UserLogin(BaseModel):
    email: EmailStr
    password: StrictStr

class UserCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: StrictStr = Field(min_length=3, max_length=100)
    email: EmailStr
    age: int = Field(ge=18, le=100)
    gender: Literal["male", "female"]
    password: StrictStr = Field(min_length=8, max_length=128)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        name_contains_number(value)
        return value


class UserUpdate(BaseModel):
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


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    age: int
    gender: Literal["male", "female"]
    posts: list["PostResponse"]
    
