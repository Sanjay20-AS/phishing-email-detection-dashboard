from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    """Credentials payload for user authentication."""

    username: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=1, max_length=128)


class TokenResponse(BaseModel):
    """Stateless JWT access token response."""

    access_token: str
    token_type: str = "bearer"
    expires_in: int


class LogoutResponse(BaseModel):
    """Response for stateless logout."""

    message: str
