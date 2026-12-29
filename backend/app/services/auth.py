"""
Auth service for Barman Trading Journal Backend.
Handles user registration, login, and token management.
"""

from sqlalchemy.orm import Session
from sqlalchemy import exc as sa_exc
from fastapi import HTTPException, status
from datetime import datetime, timedelta

from app.models.user import User
from app.schemas.user import UserCreate, UserLogin, Token, UserResponse
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    refresh_access_token,
    decode_token,
    oauth2_scheme,
)
from app.core.config import settings


class AuthService:
    """Service class for authentication operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def register(self, user_data: UserCreate, db: Session) -> Token:
        """Register a new user."""
        # Check if user already exists
        try:
            existing_user = (
                self.db.query(User).filter(User.email == user_data.email).first()
            )
            if existing_user:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already registered",
                )
        except sa_exc.SQLAlchemyError:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database error while checking existing user",
            )
        
        # Create new user
        hashed_password = get_password_hash(user_data.password)
        
        db_user = User(
            uuid=uuid.uuid4(),
            email=user_data.email.lower().strip(),
            password_hash=hashed_password,
            full_name=user_data.full_name,
            time_zone=user_data.time_zone or "Asia/Kolkata",
            currency=user_data.currency or "INR",
        )
        
        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)
        
        # Create access token
        access_token_expires = timedelta(
            minutes=settings.access_token_expire_minutes
        )
        access_token = create_access_token(
            data={"sub": str(db_user.uuid)},
            expires_delta=access_token_expires,
        )
        
        # Create refresh token
        refresh_token_expires = timedelta(days=settings.refresh_token_expire_days)
        refresh_token = create_access_token(
            data={"sub": str(db_user.uuid)},
            expires_delta=refresh_token_expires,
        )
        
        return Token(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=settings.access_token_expire_minutes * 60,
        )
    
    def login(self, username: str, password: str, db: Session) -> Token:
        """Login user and return tokens."""
        # Find user by email
        user = (
            self.db.query(User).filter(User.email == username.lower().strip()).first()
        )
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Verify password
        if not verify_password(password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Check if account is active
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User account is disabled",
            )
        
        # Create access token
        access_token_expires = timedelta(
            minutes=settings.access_token_expire_minutes
        )
        access_token = create_access_token(
            data={"sub": str(user.uuid)},
            expires_delta=access_token_expires,
        )
        
        # Create refresh token
        refresh_token_expires = timedelta(
            days=settings.refresh_token_expire_days
        )
        refresh_token = create_access_token(
            data={"sub": str(user.uuid)},
            expires_delta=refresh_token_expires,
        )
        
        return Token(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=settings.access_token_expire_minutes * 60,
        )
    
    def refresh_token(self, refresh_token: str, db: Session) -> Token:
        """Refresh access token using refresh token."""
        try:
            payload = decode_token(refresh_token)
            user_id: str = payload.get("sub")
            
            if user_id is None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid refresh token",
                    headers={"WWW-Authenticate": "Bearer"},
                )
            
            # Get user
            user = self.db.query(User).filter(User.uuid == user_id).first()
            
            if not user or not user.is_active:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="User not found or deactivated",
                    headers={"WWW-Authenticate": "Bearer"},
                )
            
            # Create new tokens
            access_token_expires = timedelta(
                minutes=settings.access_token_expire_minutes
            )
            access_token = create_access_token(
                data={"sub": str(user.uuid)},
                expires_delta=access_token_expires,
            )
            
            refresh_token_expires = timedelta(
                days=settings.refresh_token_expire_days
            )
            new_refresh_token = create_access_token(
                data={"sub": str(user.uuid)},
                expires_delta=refresh_token_expires,
            )
            
            return Token(
                access_token=access_token,
                refresh_token=new_refresh_token,
                token_type="bearer",
                expires_in=settings.access_token_expire_minutes * 60,
            )
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate refresh token",
                headers={"WWW-Authenticate": "Bearer"},
            )
    
    def logout(self, refresh_token: str, db: Session) -> dict:
        """Logout user and invalidate refresh token."""
        try:
            payload = decode_token(refresh_token)
            # In a production system, we would add the refresh token to a revoked tokens table
            # For now, we just return success
            return {"message": "Successfully logged out"}
        except HTTPException:
            raise
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error during logout",
            )
    
    def forgot_password(self, email: str, db: Session) -> dict:
        """Initiate password reset."""
        user = (
            self.db.query(User).filter(User.email == email.lower().strip()).first()
        )
        
        if not user:
            # Don't reveal whether user exists or not
            return {"message": "If an account with that email exists, a reset link has been sent"}
        
        # In a real implementation, we would:
        # 1. Generate a reset token
        # 2. Send it to the user's email
        # 2. Store it in the database with expiry
        
        # For now, return success
        return {"message": "Password reset initiation successful"}