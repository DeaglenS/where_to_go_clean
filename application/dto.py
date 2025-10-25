
from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime


@dataclass
class CategoryDTO:
    id: int
    name: str
    slug: str
    icon: str
    color: str


@dataclass
class TagDTO:
    id: int
    name: str
    slug: str


@dataclass
class PlaceListItemDTO:
    id: int
    title: str
    lat: float
    lng: float
    category: Optional[CategoryDTO] = None
    tags: List[TagDTO] = field(default_factory=list)
    is_featured: bool = False
    average_rating: float = 0.0
    reviews_count: int = 0
    image_url: Optional[str] = None # Для отображения на превью карты


@dataclass
class PlaceImageDTO:
    id: int
    url: str
    caption: str
    position: int


@dataclass
class PlaceReviewDTO:
    id: int
    user_id: int
    username: str
    title: str
    text: str
    rating: int
    created_at: datetime


@dataclass
class PlaceDetailDTO:
    id: int
    title: str
    description_short: str
    description_long: str
    lat: float
    lng: float
    imgs: List[PlaceImageDTO] = field(default_factory=list)
    category: Optional[CategoryDTO] = None
    tags: List[TagDTO] = field(default_factory=list)
    difficulty: str = ""
    duration_hours: Optional[int] = None
    price_range: str = ""
    is_featured: bool = False
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    views_count: int = 0
    likes_count: int = 0
    average_rating: float = 0.0
    reviews: List[PlaceReviewDTO] = field(default_factory=list)
