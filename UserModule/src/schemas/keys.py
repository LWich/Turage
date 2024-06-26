from pydantic import BaseModel


class KeysResponse(BaseModel):
    has_keys: bool