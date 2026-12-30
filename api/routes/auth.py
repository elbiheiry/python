from fastapi import APIRouter, Depends, status

from core.dependencies import get_auth_service
from interfaces.auth_service_interface import IAuthService
from schemas.auth import TokenResponse
from schemas.user import UserLogin


router = APIRouter()


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
)
def login(
    credentials: UserLogin,
    auth_service: IAuthService = Depends(get_auth_service),
) -> TokenResponse:
    return auth_service.login(credentials)