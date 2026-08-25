from fastapi import FastAPI,Depends
from sqlalchemy.orm import Session
from database import engine, Base, get_db
import models


Base.metadata.create_all(bind=engine)


app = FastAPI(title="Task Flow API Project")


@app.get("/")
def home():
    return {"message":"API is working!"}

@app.get("/db-test")
def db_test(db:Session = Depends(get_db)):
    return {"message":"Database Connection is Working!"}