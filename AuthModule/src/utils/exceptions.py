from typing import Any, Dict
from typing_extensions import Annotated, Doc

from fastapi import ( HTTPException, status )


class TokenIsExpired(HTTPException):
    def __init__(self, headers: Dict[str, str] | None = None) -> None:
        super().__init__(
            status.HTTP_403_FORBIDDEN, 
            'token is expired', 
            headers
        )

class IncorrectCredits(HTTPException):
    def __init__(self, headers: Dict[str, str] | None = None) -> None:
        super().__init__(
            status.HTTP_400_BAD_REQUEST,
            'incorrect credits',
            headers
        )

class IncorrectRefreshToken(HTTPException):
    def __init__(self, headers: Dict[str, str] | None = None) -> None:
        super().__init__(
            status.HTTP_403_FORBIDDEN,
            'incorrect refresh token',
            headers
        )

class MissRefreshToken(HTTPException):
    def __init__(self, headers: Dict[str, str] | None = None) -> None:
        super().__init__(
            status.HTTP_403_FORBIDDEN,
            'miss refresh token',
            headers
        )

class WrongVKToken(HTTPException):
    def __init__(self, detail: str, headers: Dict[str, str] | None = None) -> None:
        super().__init__(
            status.HTTP_400_BAD_REQUEST,
            detail,
            headers
        )
        