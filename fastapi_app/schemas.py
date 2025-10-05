from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional
from typing import Optional, Any


class UserBase(BaseModel):
    username: str
    email: str


class UserCreate(UserBase):
    password: str


class UserProfileBase(BaseModel):
    username: str
    skills: str
    experience: str
    preferences: str


class UserProfileCreate(UserProfileBase):
    pass


class TripBase(BaseModel):
    title: str
    departure_location: str
    start_date: datetime
    end_date: datetime
    duration: int
    details: str


class TripCreate(TripBase):
    pass


class TripReviewBase(BaseModel):
    rating: int
    comment: str


class TripReviewCreate(TripReviewBase):
    trip_id: int
    user_id: int


class ParseRequest(BaseModel):
    url: str
    method: str


class ParseResponse(BaseModel):
    message: str
    url: str


class TaskResult(BaseModel):
    task_id: str
    status: str
    result: Optional[Any] = None
