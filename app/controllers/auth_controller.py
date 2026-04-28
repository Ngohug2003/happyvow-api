from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Annotated

from app.constants.database import get_db
from app.schemas.requests.auth import LoginRequest
from app.schemas.requests.user import UserCreate
from app.schemas.responses.user import UserResponse
from app.schemas.responses.auth import TokenResponse
from app.schemas.responses.base_response import GenericResponse
from app.services.auth_service import AuthService
from app.services.base_service import BaseService
from app.utils.custom_log import LogRequest
from app.middlewares.permissions import CheckPermission

# Sử dụng route_class=LogRequest để tự động ghi log mọi request
auth_router = APIRouter(route_class=LogRequest, tags=["Authorization"])

@auth_router.post('/register', response_model=GenericResponse[UserResponse])
async def register(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    """Đăng ký tài khoản mới qua AuthService"""
    obj = await AuthService.create_new_account(db, payload)
    return BaseService.custom_response(UserResponse.model_validate(obj))

@auth_router.post('/login', response_model=GenericResponse[TokenResponse])
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db)):
    """Đăng nhập hệ thống qua AuthService"""
    obj = await AuthService.login(db, payload)
    return BaseService.custom_response(TokenResponse.model_validate(obj))

@auth_router.post('/refresh-token', response_model=GenericResponse)
async def refresh_token(refresh_token: str, db: AsyncSession = Depends(get_db)):
    """Làm mới token qua AuthService"""
    obj = await AuthService.refresh_token(db, refresh_token)
    return BaseService.custom_response(obj)

@auth_router.get('/me', response_model=GenericResponse[UserResponse])
async def get_my_profile(
    user_info: dict = Depends(CheckPermission()),
    db: AsyncSession = Depends(get_db)
):
    """Lấy thông tin cá nhân sử dụng CheckPermission middleware"""
    from app.repositories.user import UserRepository
    repo = UserRepository(db)
    user = await repo.get_by_id(user_info.get('user_id'))
    return BaseService.custom_response(UserResponse.model_validate(user))
