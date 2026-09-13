from fastapi import FastAPI,Depends,HTTPException
from schemas import UserCreate, UserResponse, UserLogin, TaskCreate, TaskResponse
from auth import hash_password,verify_password,create_token, get_current_user
from sqlalchemy.orm import Session
from database import engine, Base, get_db
import models


Base.metadata.create_all(bind=engine)


app = FastAPI(title="Task Flow API Project")


@app.get("/")
def home():
    return {"message":"API is working!"}

@app.post("/users", response_model = UserResponse)
def create_user(user:UserCreate, db:Session = Depends(get_db)):
    hashed_pw = hash_password(user.password)

    new_user = models.User(
        name = user.name,
        email = user.email,
        password = hashed_pw
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

@app.post("/login")
def login_user(user:UserLogin, db:Session = Depends(get_db)):
    #Find user in Database
    db_user = db.query(models.User).filter(models.User.email == user.email).first()

    #User Not Found then
    if not db_user:
        raise HTTPException(status_code=401, detail = "Invalid Credentials!")
    #Passwords doesn't match
    if not verify_password(user.password,db_user.password):
        raise HTTPException(status_code=401, detail = "Invalid Credentials!")
    #create a token after validating details
    token = create_token(data={"sub":db_user.email})
    return {"access_token":token, "token_type":"bearer"}

@app.post("/tasks",response_model = TaskResponse)
def create_task(task:TaskCreate, db:Session = Depends(get_db), email:str = Depends(get_current_user)):
    #Looking for user by email to get its id
    db_user = db.query(models.User).filter(models.User.email == email).first()

    new_task = models.Task(
        title = task.title,
        description = task.description,
        user_id = db_user.id
    )
    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return new_task

@app.get("/tasks",response_model = list[TaskResponse])
def get_tasks(db:Session = Depends(get_db), email: str = Depends(get_current_user)):
    #Finding logged in user details
    db_user = db.query(models.User).filter(models.User.email == email).first()
    tasks = db.query(models.Task).filter(models.Task.user_id == db_user.id).all()
    return tasks

@app.get("/tasks/{task_id}",response_model = TaskResponse)
def get_task(task_id : int, db:Session = Depends(get_db), email: str = Depends(get_current_user)):
    db_user = db.query(models.User).filter(models.User.email == email).first()

    task = db.query(models.Task).filter(
        models.Task.id == task_id,
        models.Task.user_id == db_user.id
    ).first()

    if not task:
        raise HTTPException(status_code = 404, detail = "Task not Found")

    return task

@app.put("/tasks/{task_id}", response_model = list[TaskResponse])
def update_task(task_id:int, updated_task:TaskCreate, db:Session = Depends(get_db), email:str = Depends(get_current_user)):
    db_user = db.query(models.User).filter(models.User.email == email).first()

    task = db.query(models.Task).filter(
        models.Task.id == task_id,
        models.Task.user_id == db_user.id
    ).first()

    if not task:
        raise HTTPException(status_code = 404, detail = "Task Not Found")

    #Updating the task

    task.title = updated_task.title
    task.description = updated_task.description

    db.commit()
    db.refresh(task)

    return task

@app.delete("/tasks/{task_id}")
def delete_task(task_id:int, db:Session = Depends(get_db), email:str = Depends(get_current_user)):
    db_user = db.query(models.User).filter(models.User.email == email).first()

    task = db.query(models.Task).filter(
        models.Task.id == task_id,
        models.Task.user_id == db_user.id
    ).first()

    if not task:
        raise HTTPException(status_code = 404, detail = "Task not found")

    db.delete(task)
    db.commit()

    return {"message":"Task Deleted Successfully!"}