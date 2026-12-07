"""Database models using SQLAlchemy."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, Boolean
from backend.db import Base


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)


class Profile(Base):
    __tablename__ = "profiles"

    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, index=True)
    name = Column(String)
    age = Column(Integer, nullable=True)
    weight = Column(Float, nullable=True)  # kg
    height = Column(Float, nullable=True)  # cm
    activity_level = Column(String, nullable=True)
    dietary_preferences = Column(JSON, nullable=True)
    allergies = Column(JSON, nullable=True)
    medical_conditions = Column(JSON, nullable=True)
    goals = Column(String, nullable=True)
    profile_complete = Column(Boolean, default=False)
    gamification_points = Column(Integer, default=0)
    level = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Scan(Base):
    __tablename__ = "scans"

    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, index=True)
    image_path = Column(String, nullable=True)
    detected_items = Column(JSON)  # List of detected food items
    confidence_scores = Column(JSON)  # Confidence for each item
    points_awarded = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)


class FoodRequest(Base):
    __tablename__ = "food_requests"

    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, index=True)
    goal = Column(String)  # weight_loss, weight_gain, maintenance
    allergies = Column(JSON)
    constraints = Column(JSON)  # {calories_per_day, etc.}
    preferred_cuisines = Column(JSON)
    generated_plan = Column(JSON)  # Diet plan result
    accepted = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class Gamification(Base):
    __tablename__ = "gamification"

    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, index=True, unique=True)
    total_points = Column(Integer, default=0)
    level = Column(Integer, default=1)
    badges = Column(JSON, default=list)  # List of badge names
    streak_days = Column(Integer, default=0)
    last_activity = Column(DateTime, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
