from fastapi import APIRouter, HTTPException, status, Path

from schemas.user_schema import (
    UserCreateRequest,
    UserUpdateRequest,
    AddressResponse,
    UserOut,
)
from services.user_service import UserService


user_router = APIRouter()


@user_router.get(
    "/{phone_number}",
    summary="Get address by phone number",
    response_model=AddressResponse,
    status_code=status.HTTP_200_OK,
)
async def get_address_by_phone(
    phone_number: str = Path(
        ..., description="Phone number (digits only, without '+')"
    ),
):
    """
    Получить сохранённый адрес по номеру телефона.

    Используется для быстрой проверки наличия данных и извлечения адреса клиента.
    Возвращает адрес, связанный с указанным номером телефона.

    - **phone_number**: Номер телефона (только цифры, без символа '+')

    Returns:
    - HTTP 200: Адрес в формате JSON, если телефон найден
    - HTTP 404: Если телефон не найден
    """
    try:
        user = await UserService.get_user(phone_number)
        return AddressResponse(address=user.address)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred: {str(e)}",
        )


@user_router.post(
    "/",
    summary="Create new phone-address pair",
    response_model=UserOut,
    status_code=status.HTTP_201_CREATED,
)
async def create_user(data: UserCreateRequest):
    """
    Зарегистрировать новую связку телефон-адрес в системе.

    Используется при первом обращении клиента или регистрации нового пользователя.
    Создаёт новую связку телефон-адрес. Сохраняет данные в Redis, используя номер телефона в качестве ключа.

    - **phone**: Номер телефона (должен начинаться с '+')
    - **address**: Адрес

    Returns:
    - HTTP 201: Если создано успешно
    - HTTP 409: Если телефон уже существует
    """
    try:
        user = await UserService.create_user(data)
        return user
    except HTTPException:
        raise
    except ValueError as e:
        # Handle validation errors
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred: {str(e)}",
        )


@user_router.put(
    "/{phone_number}",
    summary="Update user address",
    response_model=UserOut,
    status_code=status.HTTP_200_OK,
)
async def update_user_address(
    phone_number: str = Path(
        ..., description="Phone number (digits only, without '+')"
    ),
    data: UserUpdateRequest = ...,
):
    """
    Актуализировать адрес клиента.

    Используется когда клиент переехал или изменил адрес доставки.
    Обновляет адрес для указанного номера телефона.

    - **phone_number**: Номер телефона (только цифры, без символа '+')
    - **address**: Новый адрес

    Returns:
    - HTTP 200: Если телефон существует и адрес обновлён
    - HTTP 404: Если телефон не найден
    """
    try:
        user = await UserService.update_user(phone_number, data.address)
        return user
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred: {str(e)}",
        )


@user_router.delete(
    "/{phone_number}",
    summary="Delete user record (soft delete)",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_user(
    phone_number: str = Path(
        ..., description="Phone number (digits only, without '+')"
    ),
):
    """
    Удалить устаревшие или ошибочные данные из системы.

    Выполняет мягкое удаление (soft delete) - устанавливает active=False.
    Данные остаются в Redis, но помечаются как неактивные.

    - **phone_number**: Номер телефона (только цифры, без символа '+')

    Returns:
    - HTTP 204: Если запись существовала и помечена как удалённая
    - HTTP 404: Если запись не найдена
    """
    try:
        # Soft delete (set active to False)
        await UserService.delete_user(phone_number)

        # Return 204 No Content
        return None
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred: {str(e)}",
        )
