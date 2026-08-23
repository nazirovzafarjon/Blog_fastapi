from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from crud import post as post_crud
from database import get_db
from models.user import UserModel
from schemas.post import PostCreate, PostResponse, PostUpdate
from services.auth import get_current_user

router = APIRouter(
    prefix="/posts",
    tags=["Posts"],
)


@router.post("", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
def post_create(
    post: PostCreate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
):
    return post_crud.post_create(
        db=db,
        post=post,
        author_id=current_user.id,
    )


@router.get("/{post_id}", response_model=PostResponse)
def post_read_by_id(post_id: UUID, db: Session = Depends(get_db)):
    post = post_crud.post_read_by_id(
        db=db,
        post_id=post_id,
    )

    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found."
        )

    return post


@router.patch("/{post_id}", response_model=PostResponse)
def post_update_by_id(
    post_id: UUID,
    post_update: PostUpdate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
):
    post = post_crud.post_read_by_id(
        db=db,
        post_id=post_id,
    )

    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found."
        )

    if post.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to update this post."
        )

    return post_crud.post_update_by_id(
        db=db,
        post_id=post_id,
        post_update=post_update,
    )


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def post_delete_by_id(
    post_id: UUID,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
):
    post = post_crud.post_read_by_id(
        db=db,
        post_id=post_id,
    )

    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found."
        )

    if post.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to delete this post."
        )

    post_crud.post_delete_by_id(
        db=db,
        post_id=post_id,
    )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
