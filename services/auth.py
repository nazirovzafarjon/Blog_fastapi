from datetime import datetime, timedelta, timezone
from uuid import UUID

from pwdlib import PasswordHash
from sqlalchemy.orm import Session
import jwt

from crud.user import create_user, get_user_by_email, get_user_by_id, get_user_by_username
from database import get_db
from models.user import UserModel
from schemas.user import UserCreate, UserLogin

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

password_hash = PasswordHash.recommended()

SECRET_KEY = "your-secret-key-change-this-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_DAYS = 14
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(days=ACCESS_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    return password_hash.verify(password, hashed_password)


def register_user(db: Session, user: UserCreate) -> UserModel:
    if get_user_by_email(db, user.email):
        raise ValueError("Email already registered")

    if get_user_by_username(db, user.username):
        raise ValueError("Username already taken")

    hashed_password = hash_password(user.password)

    return create_user(
        db=db,
        user=user,
        password_hash=hashed_password,
    )

def login_user(db: Session, login: UserLogin):
    # 1. Find user
    user = get_user_by_email(db, login.email)

    # 2. If user is doesn't exist in db
    if not user:
        raise HTTPException(
            status_code= status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email"
        )
    
    # 3. Password matching
    if not verify_password(
        login.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Password is incorrect"
        )
    
    # 4. Check active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )
    
    # 5. Create JWT
    access_token = create_access_token(
        data={"sub": str(user.id)}
    )

    # 6. Return token
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> UserModel:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")

        if user_id is None:
            raise credentials_exception

        user_id = UUID(user_id)

    except (ValueError, jwt.PyJWTError):
        raise credentials_exception

    user = get_user_by_id(db=db, user_id=user_id)

    if user is None:
        raise credentials_exception

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )

    return user
