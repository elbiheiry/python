from typing import Protocol

from schemas.user import UserLogin

class IAuthService(Protocol):

    def login(self, credentials: UserLogin) -> dict:
        ...