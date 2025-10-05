from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
import models
import schemas
import crud
from database import SessionLocal, engine, get_db
from celery_worker.celery_worker import parse_task

# Создание всех таблиц в базе данных
models.Base.metadata.create_all(bind=engine)

app = FastAPI()

@app.post("/users/", response_model=schemas.UserCreate)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    return crud.create_user(db=db, user=user)

@app.post("/user_profiles/", response_model=schemas.UserProfileCreate)
def create_user_profile(profile: schemas.UserProfileCreate, user_id: int, db: Session = Depends(get_db)):
    return crud.create_user_profile(db=db, profile=profile, user_id=user_id)

@app.post("/trips/", response_model=schemas.TripCreate)
def create_trip(trip: schemas.TripCreate, user_id: int, db: Session = Depends(get_db)):
    return crud.create_trip(db=db, trip=trip, user_id=user_id)

@app.post("/trip_reviews/", response_model=schemas.TripReviewCreate)
def create_trip_review(review: schemas.TripReviewCreate, db: Session = Depends(get_db)):
    return crud.create_trip_review(db=db, review=review)

@app.post("/parse")
def run_parser(url: str):
    try:
        task = parse_task.delay(url, method="async")
        return {"message": "Parsing started", "task_id": task.id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/parse/{task_id}")
def get_parse_result(task_id: str):
    task = parse_task.AsyncResult(task_id)
    if task.state == "PENDING":
        return {"task_id": task.id, "status": task.state}
    elif task.state == "SUCCESS":
        return {"task_id": task.id, "status": task.state, "result": task.result}
    elif task.state == "FAILURE":
        return {"task_id": task.id, "status": task.state, "result": str(task.info)}
    else:
        return {"task_id": task.id, "status": task.state}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
