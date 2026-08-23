from sqlalchemy.orm import Session

from uuid import UUID

from models.user import UserModel
from schemas.user import UserCreate, UserUpdate


def create_user(db: Session, user: UserCreate, password_hash: str) -> UserModel:
    new_user = UserModel(
        full_name=user.full_name,
        username=user.username,
        email=user.email,
        password_hash=password_hash,
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


def get_all_users(db: Session,) -> list[UserModel]:
    return db.query(UserModel).all()


def get_user_by_id(db: Session, user_id:UUID):
    return(
        db.query(UserModel)
        .filter(UserModel.id == user_id)
        .first()
    )


def get_user_by_email(db: Session, email: str)-> UserModel | None:
    return (
        db.query(UserModel)
        .filter(UserModel.email == email)
        .first()
    )
    
    
def get_user_by_username(db: Session, username: str)-> UserModel | None:
    return (
        db.query(UserModel)
        .filter(UserModel.username == username)
        .first()
    )


def update_user(db: Session, user_id: UUID, user_update: UserUpdate) -> UserModel | None:
    user = get_user_by_id(db=db, user_id=user_id)

    if user is None:
        return None

    update_data = user_update.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(user, key, value)

    db.commit()
    db.refresh(user)

    return user


def delete_user(db: Session, user_id: UUID) -> UserModel | None:
    user = get_user_by_id(db=db, user_id=user_id)

    if user is None:
        return None

    db.delete(user)
    db.commit()

    return user
