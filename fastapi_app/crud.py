from sqlalchemy.orm import Session
import models
import schemas


def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()


def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()


def create_user(db: Session, user: schemas.UserCreate):
    db_user = models.User(username=user.username, email=user.email, hashed_password=user.password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def create_user_profile(db: Session, profile: schemas.UserProfileCreate, user_id: int):
    db_profile = models.UserProfile(**profile.dict(), user_id=user_id)
    db.add(db_profile)
    db.commit()
    db.refresh(db_profile)
    return db_profile


def create_trip(db: Session, trip: schemas.TripCreate, user_id: int):
    db_trip = models.Trip(**trip.dict(), owner_id=user_id)
    db.add(db_trip)
    db.commit()
    db.refresh(db_trip)
    return db_trip


def create_trip_review(db: Session, review: schemas.TripReviewCreate):
    db_review = models.TripReview(**review.dict())
    db.add(db_review)
    db.commit()
    db.refresh(db_review)
    return db_review
