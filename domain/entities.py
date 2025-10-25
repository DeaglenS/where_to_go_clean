
from dataclasses import dataclass, field
from typing import Optional, List
from datetime import datetime


@dataclass
class Coordinates:
    lat: float
    lng: float


@dataclass
class Category:
    id: Optional[int] = None
    name: str = ""
    slug: str = ""
    description: str = ""
    icon: str = ""
    color: str = ""


@dataclass
class Tag:
    id: Optional[int] = None
    name: str = ""
    slug: str = ""


@dataclass
class PlaceImage:
    id: Optional[int] = None
    url: Optional[str] = None         # For external source (import)
    file_path: Optional[str] = None   # For internal storage reference
    position: int = 0
    caption: str = ""


@dataclass
class PlaceRating:
    id: Optional[int] = None
    user_id: Optional[int] = None
    rating: int = 0
    created_at: Optional[datetime] = None


@dataclass
class PlaceReview:
    id: Optional[int] = None
    user_id: Optional[int] = None
    title: str = ""
    text: str = ""
    rating: int = 0
    is_approved: bool = False
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


@dataclass
class Place:
    id: Optional[int] = None
    title: str = ""
    slug: str = ""
    description_short: str = ""
    description_long: str = ""
    coordinates: Optional[Coordinates] = None
    images: List[PlaceImage] = field(default_factory=list)
    
    # Новые поля
    category: Optional[Category] = None
    tags: List[Tag] = field(default_factory=list)
    difficulty: str = ""
    duration_hours: Optional[int] = None
    price_range: str = ""
    is_active: bool = True
    is_featured: bool = False
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    # Статистика
    views_count: int = 0
    likes_count: int = 0
    average_rating: float = 0.0
    reviews_count: int = 0
