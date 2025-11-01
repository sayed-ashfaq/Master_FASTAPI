from fastapi import FastAPI, HTTPException, File, UploadFile, Form, Depends
from app.schema import PostCreate, PostResponse, UserRead, UserCreate
from app.db import Post, create_db_and_tables, get_async_session
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager
from sqlalchemy import select
from app.images import imagekit
from imagekitio.models.UploadFileRequestOptions import UploadFileRequestOptions
import shutil
import os
import uuid
import tempfile
from app.users import auth_backend, current_active_user, fastapi_users


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_tables()
    yield


app = FastAPI(lifespan=lifespan)

app.include_router(fastapi_users.get_auth_router(auth_backend), prefix="/auth/jwt", tags=["auth"])
app.include_router(fastapi_users.get_register_router(UserRead, UserCreate), prefix="/auth/jwt", tags=["auth"])
app.include_router(fastapi_users.get_reset_password_router(), prefix="/auth", tags=["auth"])
app.include_router(fastapi_users.get_verify_router(UserRead), prefix="/auth", tags=["auth"])
app.include_router(fastapi_users.get_users_router(UserRead, UserCreate), prefix="/users", tags=["users"])

@app.post("/upload")
async def upload_file(
        file: UploadFile = File(...),
        caption:str = Form(""),
        session: AsyncSession = Depends(get_async_session) # get the database object
):
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as temp_file:
            temp_file_path = temp_file.name
            shutil.copyfileobj(file.file, temp_file)

        upload_result = imagekit.upload_file(
            file = open(temp_file_path, "rb"),
            file_name = file.filename,
            options = UploadFileRequestOptions(
                use_unique_file_name=True,
                tags=['backend-upload']
            )
        )

        if upload_result.response_metadata.http_status_code == 200:

            post = Post(
                caption=caption,
                url= upload_result.url,
                file_type = "video" if file.content_type.startswith("video/") else "image",
                file_name = upload_result.name,
            )

            session.add(post)
            await session.commit()
            await session.refresh(post)
            return post

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if temp_file_path and os.path.exists(temp_file_path):
            os.unlink(temp_file_path)
        file.file.close()

@app.get("/feed")
async def feed(
        session: AsyncSession = Depends(get_async_session),

):
    result = await session.execute(select(Post).order_by(Post.created_at.desc()))
    posts = [row[0] for row in result.all()]
    posts_data = []
    for post in posts:
        posts_data.append({
            "id": str(post.id),
            "caption": post.caption,
            "url": post.url,
            "file_type": post.file_type,
            "file_name": post.file_name,
            "created_at": post.created_at.isoformat(),
        })

    return {"posts": posts_data }


@app.delete("/posts/{post_id}")
async def delete_post(post_id: str, session: AsyncSession = Depends(get_async_session)):
    try:
        post_uuid = uuid.UUID(post_id)
        result = await session.execute(select(Post).where(Post.id == post_uuid))
        post  = result.scalars().first()

        if not post:
            raise HTTPException(status_code=404, detail="Post not found")

        await session.delete(post)
        await session.commit()

        return {"Success": True, "message": "Post deleted successfully"}

    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))













# EXPERIMENTING 1

# text_posts = {
# 1: {"title": "New Post", "content": "Cool test post"},
# 2: {"title": "Python Tip", "content": "Use list comprehensions for cleaner loops."},
# 3: {"title":"Daily Motivation", "content":"Consistency beats intensity every time."},
# 4: {"title": "Fun Fact", "content" :"The first computer bug was an actual moth found in a Harvard Mark II."},
# 5: {"title": "Update", "content": "Just launched my new project! Excited to share more soon."},
# 6: {"title": "Tech Insight", "content":"Async I0 in Python can massively speed up I/0-bound tasks."},
# 7: {"title": "Quote", "content": "Programs must be written for people to read, and only incidentally for mach"},
# 8: {"title": "Weekend Plans", "content": "Might finally clean up my GitHub repos ... or just play some Minecraf"},
# 9: {"title": "Question", "content": "What's the most underrated Python library you've ever used?"},
# 10: {"title": "Mini Announcement", "content" : "New video drops tomorrow-covering the weirdest Python features!"},
# }
#
# @app.get("/posts")
# def get_all_posts(limit: int = None): # limit is the query parameter control the o/p
#     if limit:
#         return list(text_posts.values())[:limit]
#     return text_posts
#
#
# @app.get("/posts/{id}")
# def get_post(id: int) -> PostResponse:
#     if id not in text_posts:
#         raise HTTPException(status_code=404, detail="Post not found")
#     return text_posts.get(id)
#
#
# @app.post("/posts") # frontend to server
# def create_post(post: PostCreate) -> PostResponse:
#     new_post = {"title": post.title, "content": post.content}
#     text_posts[max(text_posts.keys())+1] = new_post
#     return new_post
