from fastapi import FastAPI

from database import Base, engine
import models.user, models.post
from routers import web, auth, user, post

Base.metadata.create_all(bind=engine)

app = FastAPI()


app.include_router(web.router)
app.include_router(auth.router)
app.include_router(user.router)
app.include_router(post.router)