"""Authentication service for user management and JWT tokens."""

import secrets
from datetime import datetime, timedelta
from typing import Optional
from uuid import UUID

import bcrypt
from jose import JWTError, jwt

from ..core.config import get_settings
from ..domain.entities import User
from ..domain.value_objects import UserRole
from ..utils.logging import get_logger

logger = get_logger(__name__)


class AuthService:
    """Service for handling authentication and authorization."""

    def __init__(self):
        settings = get_settings()
        self.secret_key = settings.secret_key
        self.algorithm = settings.jwt_algorithm
        self.access_token_expire_minutes = settings.jwt_access_token_expire_minutes
        self.refresh_token_expire_days = settings.jwt_refresh_token_expire_days

    def hash_password(self, password: str) -> str:
        """Hash a password using bcrypt."""
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash."""
        return bcrypt.checkpw(
            plain_password.encode('utf-8'),
            hashed_password.encode('utf-8')
        )

    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """Create a JWT access token."""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)

        to_encode.update({"exp": expire, "type": "access"})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt

    def create_refresh_token(self, data: dict) -> str:
        """Create a JWT refresh token."""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(days=self.refresh_token_expire_days)
        to_encode.update({"exp": expire, "type": "refresh"})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt

    def decode_token(self, token: str) -> dict:
        """Decode and validate a JWT token."""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except JWTError as e:
            logger.error(f"Token decode error: {e}")
            raise ValueError("Invalid token")

    def create_tokens(self, user: User) -> dict:
        """Create access and refresh tokens for a user."""
        token_data = {
            "sub": str(user.id),
            "username": user.username,
            "email": user.email,
            "role": user.role.value,
            "user_id": str(user.id)
        }

        access_token = self.create_access_token(token_data)
        refresh_token = self.create_refresh_token(token_data)

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": self.access_token_expire_minutes * 60,
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "role": user.role.value,
                "full_name": user.full_name,
            }
        }

    def refresh_access_token(self, refresh_token: str) -> dict:
        """Refresh an access token using a refresh token."""
        try:
            payload = self.decode_token(refresh_token)

            if payload.get("type") != "refresh":
                raise ValueError("Invalid token type")

            user_id = payload.get("user_id")
            if not user_id:
                raise ValueError("Invalid token payload")

            # Create new access token with same data
            token_data = {
                "sub": user_id,
                "username": payload.get("username"),
                "email": payload.get("email"),
                "role": payload.get("role"),
                "user_id": user_id
            }

            access_token = self.create_access_token(token_data)

            return {
                "access_token": access_token,
                "token_type": "bearer",
                "expires_in": self.access_token_expire_minutes * 60
            }

        except Exception as e:
            logger.error(f"Token refresh error: {e}")
            raise ValueError("Invalid refresh token")

    def generate_password_reset_token(self, user_id: UUID) -> str:
        """Generate a password reset token."""
        token_data = {
            "sub": str(user_id),
            "type": "password_reset",
            "exp": datetime.utcnow() + timedelta(hours=24)
        }
        return jwt.encode(token_data, self.secret_key, algorithm=self.algorithm)

    def verify_password_reset_token(self, token: str) -> Optional[UUID]:
        """Verify a password reset token and return user ID."""
        try:
            payload = self.decode_token(token)
            if payload.get("type") != "password_reset":
                return None
            return UUID(payload.get("sub"))
        except Exception:
            return None

    def generate_verification_token(self, user_id: UUID) -> str:
        """Generate an email verification token."""
        token_data = {
            "sub": str(user_id),
            "type": "email_verification",
            "exp": datetime.utcnow() + timedelta(days=7)
        }
        return jwt.encode(token_data, self.secret_key, algorithm=self.algorithm)

    def verify_verification_token(self, token: str) -> Optional[UUID]:
        """Verify an email verification token and return user ID."""
        try:
            payload = self.decode_token(token)
            if payload.get("type") != "email_verification":
                return None
            return UUID(payload.get("sub"))
        except Exception:
            return None

    @staticmethod
    def generate_secure_token(length: int = 32) -> str:
        """Generate a secure random token."""
        return secrets.token_urlsafe(length)

    def validate_user_permissions(self, user_role: UserRole, required_role: UserRole) -> bool:
        """Validate if user has required permissions."""
        return user_role.value >= required_role.value

    def get_user_permissions(self, user_role: UserRole) -> list[str]:
        """Get list of permissions for a user role."""
        permissions = []

        if user_role.value >= UserRole.USER.value:
            permissions.extend([
                "read:own_profile",
                "update:own_profile",
                "read:rate_cases",
                "read:cost_studies",
                "read:analyses"
            ])

        if user_role.value >= UserRole.ANALYST.value:
            permissions.extend([
                "create:rate_cases",
                "update:rate_cases",
                "create:cost_studies",
                "update:cost_studies",
                "create:analyses",
                "update:analyses"
            ])

        if user_role.value >= UserRole.ADMIN.value:
            permissions.extend([
                "delete:rate_cases",
                "delete:cost_studies",
                "delete:analyses",
                "manage:users",
                "view:audit_logs",
                "manage:system"
            ])

        if user_role.value >= UserRole.SUPERUSER.value:
            permissions.extend([
                "manage:superuser",
                "delete:users",
                "system:maintenance"
            ])

        return permissions