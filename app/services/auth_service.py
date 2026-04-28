from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User
from app.schemas.requests.auth import LoginRequest
from app.schemas.requests.user import UserCreate
from app.services.base_service import BaseService
from app.utils.custom_exception import CustomException
from app.repositories.user import UserRepository
from app.utils.security import hash_password, verify_password, create_access_token

class AuthService(BaseService):

    @classmethod
    async def create_new_account(cls, db_session: AsyncSession, request_data: UserCreate):
        repo = UserRepository(db_session)
        obj = await repo.get_by_email(request_data.email.lower())
        if obj:
            raise CustomException(400, "Email đã tồn tại.")
        
        new_user = User(
            email=request_data.email.lower(),
            full_name=request_data.full_name,
            phone=request_data.phone,
            hashed_password=hash_password(request_data.password), # Dùng chuẩn security.py
        )
        return await repo.create(new_user)

    @classmethod
    async def login(cls, db_session: AsyncSession, request_data: LoginRequest):
        repo = UserRepository(db_session)
        user = await repo.get_by_email(request_data.email)
        
        if not user or not verify_password(request_data.password, user.hashed_password):
            raise CustomException(401, "Email hoặc mật khẩu không chính xác.")

        if not user.is_active:
            raise CustomException(403, "Tài khoản đang bị khóa.")

        # Tạo payload khớp với get_current_user (sub = user_id)
        access_token = create_access_token(data={"sub": str(user.id)})
        
        return {
            "user": user, # Trả về cả object user để Pydantic tự parse đầy đủ các trường
            "access_token": access_token
        }

    @classmethod
    async def refresh_token(cls, db_session: AsyncSession, refresh_token: str):
        # Logic refresh token nếu cần, hiện tại dùng chung create_access_token
        from app.utils.security import decode_token
        payload = decode_token(refresh_token)
        if not payload:
            raise CustomException(401, "Token không hợp lệ.")
            
        user_id = payload.get("sub")
        repo = UserRepository(db_session)
        user = await repo.get_by_id(user_id)
        
        if not user or not user.is_active:
            raise CustomException(401, "Người dùng không tồn tại hoặc bị khóa.")

        return {
            "access_token": create_access_token(data={"sub": str(user.id)})
        }
