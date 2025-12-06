from pydantic import BaseModel, Field, field_validator


class UserOut(BaseModel):
    phone_number: str
    address: str
    active: bool


class UserCreateRequest(BaseModel):
    """Schema for creating a new user"""

    phone: str = Field(
        min_length=5, max_length=16, description="Phone number (must start with '+')"
    )
    address: str = Field(max_length=255, description="User address")

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        """
        Проверяет номер телефона: он должен начинаться с символа «+».
        Если да, исключает этот символ и проверяет, состоит ли оставшаяся строка из цифр.
        Возвращает только строку цифр.
        """
        if not v.startswith("+"):
            raise ValueError("Phone number must start with '+' symbol")

        # Remove the '+' symbol
        digits_only = v[1:]

        # Check if remaining part is all digits
        if not digits_only.isdigit():
            raise ValueError("Phone number must contain only digits after '+' symbol")

        # Return just the digit string (without '+')
        return digits_only


class UserUpdateRequest(BaseModel):
    """Schema for updating user address"""

    address: str = Field(max_length=255, description="New address")


class AddressResponse(BaseModel):
    """Schema for address response"""

    address: str
