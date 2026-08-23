from sqlalchemy.orm import Session

from uuid import UUID

from models.post import PostModel
from schemas.post import PostCreate, PostUpdate
from services.slug import generate_slug


def _create_unique_slug(db: Session, title: str, post_id: UUID | None = None) -> str:
    base_slug = generate_slug(title)
    slug = base_slug
    counter = 1

    while True:
        query = db.query(PostModel).filter(PostModel.slug == slug)

        if post_id is not None:
            query = query.filter(PostModel.id != post_id)

        if query.first() is None:
            return slug

        counter += 1
        slug = f"{base_slug}-{counter}"


def post_create(db: Session, post: PostCreate, author_id: UUID) -> PostModel:
    new_post = PostModel(
        title=post.title,
        slug=_create_unique_slug(db=db, title=post.title),
        content=post.content,
        image_url=post.image_url,
        author_id=author_id,
    )

    db.add(new_post)
    db.commit()
    db.refresh(new_post)

    return new_post


def post_read_by_id(db: Session, post_id: UUID) -> PostModel | None:
    return (
        db.query(PostModel)
        .filter(PostModel.id == post_id)
        .filter(PostModel.is_deleted.is_(False))
        .first()
    )


def post_update_by_id(
    db: Session,
    post_id: UUID,
    post_update: PostUpdate,
) -> PostModel | None:
    post = post_read_by_id(db=db, post_id=post_id)

    if post is None:
        return None

    update_data = post_update.model_dump(exclude_unset=True)

    if "title" in update_data:
        post.slug = _create_unique_slug(
            db=db,
            title=update_data["title"],
            post_id=post_id,
        )

    for key, value in update_data.items():
        setattr(post, key, value)

    db.commit()
    db.refresh(post)

    return post


def post_delete_by_id(db: Session, post_id: UUID) -> PostModel | None:
    post = post_read_by_id(db=db, post_id=post_id)

    if post is None:
        return None

    post.is_deleted = True
    db.commit()
    db.refresh(post)

    return post
