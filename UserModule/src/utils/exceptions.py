from typing import Dict

from fastapi import ( HTTPException, status )


class IncorrectCredits(HTTPException):
    def __init__(self, headers: Dict[str, str] | None = None) -> None:
        super().__init__(
            status.HTTP_400_BAD_REQUEST,
            'incorrect credits',
            headers
        )


class IncorrectHash(HTTPException):
    def __init__(self, headers: Dict[str, str] | None = None) -> None:
        super().__init__(
            status.HTTP_400_BAD_REQUEST,
            'Incorrect hash',
            headers
        )
        