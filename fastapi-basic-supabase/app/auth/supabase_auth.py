from supabase import create_client, Client
from typing import Optional, Dict, Any
import httpx
from jose import jwt, JWTError
from loguru import logger

from app.config import settings


class SupabaseAuth:
    def __init__(self):
        self.client: Client = create_client(
            settings.supabase_url, settings.supabase_anon_key
        )
        self.service_client: Client = create_client(
            settings.supabase_url, settings.supabase_service_role_key
        )
        self.jwt_secret = settings.supabase_jwt_secret

    async def verify_supabase_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Verify Supabase JWT token."""
        try:
            # Decode without verification first to get the payload
            unverified_payload = jwt.get_unverified_claims(token)

            # Verify the token with Supabase JWT secret
            payload = jwt.decode(
                token, self.jwt_secret, algorithms=["HS256"], audience="authenticated"
            )

            return payload
        except JWTError as e:
            logger.error(f"JWT verification failed: {e}")
            return None

    async def send_magic_link(
        self, email: str, redirect_to: Optional[str] = None
    ) -> Dict[str, Any]:
        """Send magic link for passwordless authentication."""
        try:
            options = {}
            if redirect_to:
                options["redirect_to"] = redirect_to

            response = self.client.auth.sign_in_with_otp(
                {"email": email, "options": options}
            )

            return {"success": True, "message": "Magic link sent successfully"}
        except Exception as e:
            logger.error(f"Failed to send magic link: {e}")
            return {"success": False, "error": str(e)}

    async def verify_otp(self, email: str, token: str) -> Optional[Dict[str, Any]]:
        """Verify OTP token from magic link."""
        try:
            response = self.client.auth.verify_otp(
                {"email": email, "token": token, "type": "email"}
            )

            if response.user:
                return {"user": response.user, "session": response.session}
            return None
        except Exception as e:
            logger.error(f"OTP verification failed: {e}")
            return None

    async def get_user_by_id(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user by ID using service role."""
        try:
            response = self.service_client.auth.admin.get_user_by_id(user_id)
            return response.user if response else None
        except Exception as e:
            logger.error(f"Failed to get user by ID: {e}")
            return None

    async def update_user_metadata(
        self, user_id: str, metadata: Dict[str, Any]
    ) -> bool:
        """Update user metadata."""
        try:
            self.service_client.auth.admin.update_user_by_id(
                user_id, {"user_metadata": metadata}
            )
            return True
        except Exception as e:
            logger.error(f"Failed to update user metadata: {e}")
            return False

    async def create_user(
        self, email: str, password: str, metadata: Optional[Dict[str, Any]] = None
    ) -> Optional[Dict[str, Any]]:
        """Create a new user."""
        try:
            user_data = {"email": email, "password": password, "email_confirm": True}

            if metadata:
                user_data["user_metadata"] = metadata

            response = self.service_client.auth.admin.create_user(user_data)
            return response.user if response else None
        except Exception as e:
            logger.error(f"Failed to create user: {e}")
            return None

    async def delete_user(self, user_id: str) -> bool:
        """Delete a user."""
        try:
            self.service_client.auth.admin.delete_user(user_id)
            return True
        except Exception as e:
            logger.error(f"Failed to delete user: {e}")
            return False


supabase_auth = SupabaseAuth()
