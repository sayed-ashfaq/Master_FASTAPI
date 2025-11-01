import uvicorn

if __name__ == "__main__":
    uvicorn.run("app.app:app", host="localhost", port=8001, reload=True)

    # host usually "0.0.0.0" it is the domain that run on any available domain