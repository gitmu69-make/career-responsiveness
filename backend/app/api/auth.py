"""
Authentication API endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import timedelta
from app.database import get_db
from app.models import User, Student, Employer, UserType
from app.schemas import UserRegister, UserLogin, TokenResponse, TokenRefresh, UserResponse
from app.security import PasswordHasher, JWTHandler, get_current_user
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/auth", tags=["authentication"])


@router.post("/register", response_model=dict, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserRegister, db: Session = Depends(get_db)):
    """
    Register a new user (student, employer, educator, or admin)
    """
    # Check if email already exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Hash password
    password_hash = PasswordHasher.hash_password(user_data.password)

    # Create new user
    new_user = User(
        email=user_data.email,
        password_hash=password_hash,
        first_name=user_data.first_name,
        last_name=user_data.last_name,
        user_type=user_data.user_type,
        is_active=True,
        is_verified=False  # Would require email verification in production
    )
    db.add(new_user)
    db.flush()  # Flush to get the user ID without committing

    # Create role-specific profile
    if user_data.user_type == UserType.STUDENT:
        student_profile = Student(user_id=new_user.id)
        db.add(student_profile)
    elif user_data.user_type == UserType.EMPLOYER:
        employer_profile = Employer(
            user_id=new_user.id,
            company_name="Your Company"  # To be updated later
        )
        db.add(employer_profile)

    db.commit()
    db.refresh(new_user)

    logger.info(f"New user registered: {new_user.email} ({new_user.user_type})")

    return {
        "id": str(new_user.id),
        "email": new_user.email,
        "user_type": new_user.user_type,
        "message": "Registration successful. Please verify your email."
    }


@router.post("/login", response_model=TokenResponse)
async def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """
    Login with email and password
    Returns access and refresh tokens
    """
    # Find user by email
    user = db.query(User).filter(User.email == credentials.email).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    # Verify password
    if not PasswordHasher.verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )

    # Generate tokens
    access_token = JWTHandler.create_access_token(subject=str(user.id))
    refresh_token = JWTHandler.create_refresh_token(subject=str(user.id))

    logger.info(f"User logged in: {user.email}")

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=30 * 60  # 30 minutes in seconds
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(refresh_data: TokenRefresh):
    """
    Refresh access token using refresh token
    """
    user_id = JWTHandler.verify_token(refresh_data.refresh_token)

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token"
        )

    # Generate new access token
    access_token = JWTHandler.create_access_token(subject=user_id)

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=30 * 60
    )


@router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(current_user: User = Depends(get_current_user)):
    """
    Logout user (mostly for frontend to clear tokens)
    """
    logger.info(f"User logged out: {current_user.email}")
    return {"message": "Successfully logged out"}


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """
    Get current user info
    """
    return current_user


@router.post("/verify-email")
async def verify_email(token: str):
    """
    Verify user email (placeholder for email verification flow)
    """
    # In a real app, this would verify an email token
    return {"message": "Email verification would be implemented here"}
