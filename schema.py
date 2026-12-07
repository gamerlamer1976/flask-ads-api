import pydantic
from typing import Optional, Type
from errors import HttpError


class CreateUserSchema(pydantic.BaseModel):
    email: str
    password: str

    @pydantic.field_validator("password")
    @classmethod
    def secure_password(cls, value: str):
        if len(value) < 8:
            raise ValueError("Пароль должен содержать минимум 8 символов")
        return value


class UpdateUserSchema(pydantic.BaseModel):
    email: Optional[str] = None
    password: Optional[str] = None

    @pydantic.field_validator("password")
    @classmethod
    def secure_password(cls, value: str):
        if len(value) < 8:
            raise ValueError("Пароль должен содержать минимум 8 символов")
        return value


class CreateAdSchema(pydantic.BaseModel):
    title: str
    description: str


class UpdateAdSchema(pydantic.BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None


def validate(schema_class: Type[pydantic.BaseModel], json_data: dict | None):
    if json_data is None:
        raise HttpError(400, "Получен пустой JSON")

    try:
        schema_obj = schema_class(**json_data)
        return schema_obj.model_dump(exclude_none=True)
    except pydantic.ValidationError as error:
        raise HttpError(400, error.errors())
