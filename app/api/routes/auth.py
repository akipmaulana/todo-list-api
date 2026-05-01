from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.config import settings
from app.core.security import create_access_token, hash_password, verify_password
from app.database import get_db
from app.models.user import User
from app.schemas.user import RegisterResponse, Token, UserCreate

router = APIRouter(prefix="/auth", tags=["Authentication"])

_ERROR_RESPONSES = {
    400: {"description": "Bad request (e.g. email already registered)"},
    422: {"description": "Validation error"},
}


@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
    responses=_ERROR_RESPONSES,
    summary="Register a new user",
    description=(
        "Create a new account with an email address and password. "
        "Returns a JWT token that can be used immediately."
    ),
)
def register(payload: UserCreate, db: Session = Depends(get_db)) -> RegisterResponse:
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )
    user = User(
        email=payload.email,
        password_hash=hash_password(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    token = create_access_token(user.id)
    return RegisterResponse(message="User registered successfully", token=token)


@router.post(
    "/login",
    response_model=Token,
    responses={401: {"description": "Invalid email or password"}},
    summary="Login and obtain a JWT token",
    description=(
        "Authenticate with email and password. "
        "Copy the returned `access_token`, click **Authorize** at the top of the page, "
        "and paste it to unlock protected endpoints."
    ),
)
def login(payload: UserCreate, db: Session = Depends(get_db)) -> Token:
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    token = create_access_token(user.id)
    return Token(
        access_token=token,
        token_type="bearer",
        expires_in=settings.JWT_EXPIRE_MINUTES * 60,
    )

