from fastapi import FastAPI

app = FastAPI(title="Task Flow API Project")

@app.get("/")
def home():
    return {"message":"API is working!"}