#About: if a airline member can login, password authentication verification

from fastapi import APIRouter, HTTPException, status
from backend.services.airline_member_auth import *
from pydantic import BaseModel, Field

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)
class LoginRequest(BaseModel):
    username: str = Field(min_length=3, max_length=100)
    password: str = Field(min_length=8, max_length=128)

class SignupRequest(BaseModel):
    airline_code: str = Field(min_length=2, max_length=10)
    username: str = Field(min_length=3, max_length=100)
    password: str = Field(min_length=8, max_length=128)

class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    member_id: int
    username: str
    airline_code: str
    
@router.post("/signup", status_code=status.HTTP_201_CREATED)
def airline_member_signup(request: SignupRequest):

    try:
        member_id = create_airline_member(
            airline_code=request.airline_code,
            username=request.username,
            password=request.password,
        )

        return {
            "message": "Account created successfully. Please log in.",
            "member_id": member_id,
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


@router.post("/login", response_model=LoginResponse)
def airline_member_login(request: LoginRequest):
    result = login_airline_member(
        username=request.username,
        password=request.password,
    )

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    return result