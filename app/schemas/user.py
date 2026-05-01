from pydantic import BaseModel, EmailStr, field_validator


class UserCreate(BaseModel):
    email: EmailStr
    password: str

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"email": "alice@example.com", "password": "supersecret123"}
            ]
        }
    }

    @field_validator("password")
    @classmethod
    def password_min_length(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v


class UserResponse(BaseModel):
    id: int
    email: str

    model_config = {"from_attributes": True}


class RegisterResponse(BaseModel):
    message: str
    token: str

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "message": "User registered successfully",
                    "token": "<jwt_token>",
                }
            ]
        }
    }


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "access_token": "<jwt_token>",
                    "token_type": "bearer",
                    "expires_in": 3600,
                }
            ]
        }
    }

