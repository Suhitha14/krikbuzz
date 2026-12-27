
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    role: str
    is_active: bool

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


class TeamCreate(BaseModel):
    name: str
    short_name: str


class TeamResponse(BaseModel):
    id: int
    name: str
    short_name: str

    class Config:
        from_attributes = True

class PlayerCreate(BaseModel):
    name: str
    role: Optional[str] = None
    team_id: int


class PlayerResponse(BaseModel):
    id: int
    name: str
    role: Optional[str]
    team_id: int

    class Config:
        from_attributes = True

class MatchCreate(BaseModel):
    team1_id: int
    team2_id: int
    venue: Optional[str] = None
    match_type: str = "T20"


class MatchResponse(BaseModel):
    id: int
    team1_id: int
    team2_id: int
    venue: Optional[str]
    match_type: str
    status: str

    class Config:
        from_attributes = True

class DeliveryCreate(BaseModel):
    innings: int
    batting_team_id: int
    bowling_team_id: int
    striker_id: Optional[int] = None
    non_striker_id: Optional[int] = None
    bowler_id: Optional[int] = None
    batter_runs: int = 0
    extra_runs: int = 0
    extra_type: Optional[str] = None
    is_legal: bool = True
    wicket_type: Optional[str] = None
    player_out_id: Optional[int] = None

class PredictionCreate(BaseModel):
    innings: int
    over_number: int
    predicted_bucket: str


class PredictionResponse(BaseModel):
    id: int
    user_id: int
    match_id: int
    innings: int
    over_number: int
    predicted_bucket: str
    points: int

    class Config:
        from_attributes = True

class LeaderboardResponse(BaseModel):
    rank: int
    user_id: int
    username: str
    total_points: int

class ChatMessageCreate(BaseModel):
    message: str



class ChatMessageResponse(BaseModel):
    id: int
    user_id: int
    username: str
    match_id: int
    message: str
    created_at: datetime


    class Config:
        from_attributes = True

class AskMatchRequest(BaseModel):
    question: str


class AskMatchResponse(BaseModel):
    question: str
    answer: str