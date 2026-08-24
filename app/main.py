from fastapi import FastAPI
from database import engine, Base
import models

Base.metadata.create_all(bind=engine)


app = FastAPI(title="Task Flow API Project")


@app.get("/")
def home():
    return {"message":"API is working!"}