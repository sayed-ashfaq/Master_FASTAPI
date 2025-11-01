## Understanding WebApp Architecture
Suppose we have an URL https://training.devlaunch.us/tim?video=123
Domain[.com/.us/.in] - path/endpoint[tim/page name] - Query parameters[anything after ?]

That's what url basically consists

## Request/Response
- Request sent by client/website[Front End] to Backend[do necessary action]
- and then Response is given by Backend server[API/server]
- API - Application programming interface act as door to get/post any response.

Request Components
1. Type/Method - Get, Delete, Post, Put[Update], Get[{bookid}: Get the book based on ID]
2. Path - Endpoint path
3. Body - Additional data like images, caption or anything
4. Headers - User information, singed in, Identity

Response Components
1. Status Code - 404, result of request, [200 - successful], Many more
2. Body - Same as above
3. Headers - Authentication data

Example for Request/Respone

Request Components: 
Type: PATCH/PUT both are same
Path: /api/post/45535
Body: Code block - title and caption change

**Think API in FASTAPI as backend server that handles all data operations like Creating, reading, Updating and deleting**

## Understanding FASTAPI commands
1. You define Endpoints using decorator
   2. A decorator is a ...
   3. Then the function the output should always be pydantic object or Python dictionary
   4. JSON - JavaScript Obeject Notaion is the format that deals with data acroass the web. So always output JSON object
1. uvicorn is used to run the fastapi 
   1. You can run it on cmd or using main function that is similar to this
    ```python
    import uvicorn

    if __name__ == "__main__":
        uvicorn.run("app.app:app", host="0.0.0.0", port=8000, reload=True)

    # host usually "0.0.0.0" it is the domain that run on any available domain
    ```
   2. in app.app:app First is the folder.filename:[:app] it is the object you defined for FASTAPI

2. Endpoint: docs
   3. THis will give the information about endpoint types where you can monitor and test them out.
   4. Using `Try it out` button you can check you API endpoints

3. Endpoint: redoc
   4. Similar to docs, newer version

5. Pathparameters
   6. You set the parameter and define them in function so that it will get the only relevant information what user asked for

6. Raising errors and status code
   7. Using FASTAPI HTTPS method you raise error whether it is not found, or failed or rejected etc etc
   8. Status code are ... for example 404 : Not found, 401 

7. Request body and post
   8.  Post is used to upload the document where you can define how to store them and all

7. Pydantic setting passing
   8. You can default the output or input on what you want in what type...


# initializing Database
**ORM: Object Relation Mapping** : replacing sql with python to work with database like creating, updating, and more.

Step 1: Is to structure your database or table as per your need, it will store the users data, uploaded document and meteadata we defined

Step 2: Connect the database in the fastapi using fucntions
   ```python
      @asynccontextmanager
      async def lifespan(app: FastAPI):
          await create_db_and_tables()
          yield

    app = FastAPI(lifespan=lifespan)
   ```

About session asyncsession...

Getting the post using sqlalchemy select

I mean we have to show them right for that you have to retrieve the lastest record
You need to sort it and get the first or last result depeding on the sorting order.
for example
```python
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
```

## Image and video upload

we are using imagekit io here where you need imagekit public key, private key and url endpoitn
Signin to get them


`shutil`: use case`... with example

more about imagekit, parameters resizeing...

## JWT authentication

User -> Login creadentails -> signin -> send login details to auth -> jwt check user credentials -> generated singed jwt token which indentifys as user
-> store jwt in her browser

From the point she got her token she can use any request or API, basically access to all endpoints

