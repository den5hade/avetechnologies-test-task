import logging
from fastapi import HTTPException, status

from core.database_manager import db_manager
from schemas.user_schema import UserCreateRequest, UserOut


logger = logging.getLogger(__name__)


class UserService:
    """
    Сервис пользователей для обработки всей бизнес-логики, связанной с пользователями.
    Хранит данные в Redis в виде: user:{phone_number} -> address (простая строка)
    Статус активности хранится отдельно: user:{phone_number}:active -> "true"/"false"
    """

    @staticmethod
    def _get_user_key(phone_number: str) -> str:
        """Generate Redis key for user address"""
        return f"user:{phone_number}"

    @staticmethod
    def _get_active_key(phone_number: str) -> str:
        """Generate Redis key for user active status"""
        return f"user:{phone_number}:active"

    @staticmethod
    async def create_user(user_data: UserCreateRequest) -> UserOut:
        """
        Create a new user with phone_number: address pair

        Args:
            user_data: UserCreateRequest schema with phone and address

        Returns:
            UserOut: Created user data

        Raises:
            HTTPException: If user with phone_number already exists
        """
        redis_client = db_manager.get_client()
        if not redis_client:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Database connection not available",
            )

        phone_number = user_data.phone
        user_key = UserService._get_user_key(phone_number)
        active_key = UserService._get_active_key(phone_number)

        # Check if user already exists
        existing_address = await redis_client.get(user_key)
        if existing_address:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"User with phone number {phone_number} already exists",
            )

        # Store phone_number:address as simple key-value pair
        await redis_client.set(user_key, user_data.address)

        # Store active status separately (default to True for new users)
        await redis_client.set(active_key, "true")

        logger.info(f"User created successfully: {phone_number}")
        return UserOut(
            phone_number=phone_number, address=user_data.address, active=True
        )

    @staticmethod
    async def get_user(phone_number: str) -> UserOut:
        """
        Get user by phone_number

        Args:
            phone_number: User's phone number

        Returns:
            UserOut: User data

        Raises:
            HTTPException: If user not found
        """
        redis_client = db_manager.get_client()
        if not redis_client:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Database connection not available",
            )

        user_key = UserService._get_user_key(phone_number)
        active_key = UserService._get_active_key(phone_number)

        # Get address by phone_number
        address = await redis_client.get(user_key)

        if not address:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User with phone number {phone_number} not found",
            )

        # Get active status
        active_str = await redis_client.get(active_key)
        active = active_str.lower() == "true" if active_str else True

        return UserOut(phone_number=phone_number, address=address, active=active)

    @staticmethod
    async def update_user(phone_number: str, address: str) -> UserOut:
        """
        Update user's address

        Args:
            phone_number: User's phone number
            address: New address

        Returns:
            UserOut: Updated user data

        Raises:
            HTTPException: If user not found
        """
        redis_client = db_manager.get_client()
        if not redis_client:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Database connection not available",
            )

        user_key = UserService._get_user_key(phone_number)
        active_key = UserService._get_active_key(phone_number)

        # Check if user exists
        existing_address = await redis_client.get(user_key)
        if not existing_address:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User with phone number {phone_number} not found",
            )

        # Update address (change address)
        await redis_client.set(user_key, address)

        # Get active status
        active_str = await redis_client.get(active_key)
        active = active_str.lower() == "true" if active_str else True

        logger.info(f"User address updated successfully: {phone_number}")
        return UserOut(phone_number=phone_number, address=address, active=active)

    @staticmethod
    async def delete_user(phone_number: str) -> UserOut:
        """
        Soft delete user by setting active to False

        Args:
            phone_number: User's phone number

        Returns:
            UserOut: Updated user data with active=False

        Raises:
            HTTPException: If user not found
        """
        redis_client = db_manager.get_client()
        if not redis_client:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Database connection not available",
            )

        user_key = UserService._get_user_key(phone_number)
        active_key = UserService._get_active_key(phone_number)

        # Check if user exists
        address = await redis_client.get(user_key)
        if not address:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User with phone number {phone_number} not found",
            )

        # Change active to False (soft delete)
        await redis_client.set(active_key, "false")

        logger.info(f"User soft deleted (active=False): {phone_number}")
        return UserOut(phone_number=phone_number, address=address, active=False)
