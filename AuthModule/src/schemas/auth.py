from pydantic import BaseModel


class TokensResponse(BaseModel):
    expires_in: int
    access_token: str 
    refresh_token: str
    