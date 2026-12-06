
from bson import ObjectId
from pymongo.errors import DuplicateKeyError

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)

from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

import jwt

from app.core.database import db

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)

from app.models.user_model import user_document

from app.schemas.user_auth import (
    SignupRequest,
    LoginRequest,
    TokenResponse,
    UserResponse
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

security = HTTPBearer()


# AUTHENTICATION DEPENDENCY
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):

    token = credentials.credentials

    try:
        payload = decode_access_token(token)

        user_id = payload.get("sub")

        if not user_id or not ObjectId.is_valid(user_id):
            raise HTTPException(
                status_code=401,
                detail="Invalid token"
            )

        user = await db.users.find_one({
            "_id": ObjectId(user_id)
        })

        if not user or not user.get("is_active", False):
            raise HTTPException(
                status_code=401,
                detail="User not found or inactive"
            )

        return user

    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )


# SIGNUP API
@router.post(
    "/signup",
    status_code=status.HTTP_201_CREATED
)
async def signup(request: SignupRequest):

    existing_user = await db.users.find_one({
        "email": request.email.lower()
    })

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    document = user_document(
        name=request.name,
        email=request.email,
        password_hash=hash_password(request.password)
    )

    try:

        result = await db.users.insert_one(document)

    except DuplicateKeyError:

        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    return {
        "message": "Account created successfully",
        "user_id": str(result.inserted_id),
        "email": request.email.lower()
    }


# LOGIN API
@router.post(
    "/login",
    response_model=TokenResponse
)
async def login(request: LoginRequest):

    user = await db.users.find_one({
        "email": request.email.lower()
    })

    if not user:

        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not verify_password(
        request.password,
        user["password_hash"]
    ):

        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not user.get("is_active", False):

        raise HTTPException(
            status_code=403,
            detail="Account is inactive"
        )

    token = create_access_token(
        str(user["_id"])
    )

    return {
        "access_token": token,
        "token_type": "bearer",

        "user": {
            "id": str(user["_id"]),
            "name": user["name"],
            "email": user["email"]
        }
    }


# GET CURRENT USER API
@router.get(
    "/me",
    response_model=UserResponse
)
async def get_me(
    current_user: dict = Depends(get_current_user)
):

    return {
        "id": str(current_user["_id"]),
        "name": current_user["name"],
        "email": current_user["email"]
    }
