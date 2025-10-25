
from typing import List, Dict, Any, Optional
from domain.repositories import PlaceRepository
from .dto import PlaceListItemDTO, PlaceDetailDTO, CategoryDTO, TagDTO, PlaceImageDTO, PlaceReviewDTO


def list_places_uc(repo: PlaceRepository, filters: Optional[Dict[str, Any]] = None, search: Optional[str] = None, page: int = 1, page_size: int = 10) -> List[PlaceListItemDTO]:
    items = []
    for p in repo.list_places(filters=filters, search=search, page=page, page_size=page_size):
        if not p.coordinates:
            continue
        
        category_dto = None
        if p.category:
            category_dto = CategoryDTO(id=p.category.id, name=p.category.name, slug=p.category.slug, icon=p.category.icon, color=p.category.color)
        
        tags_dto = [TagDTO(id=t.id, name=t.name, slug=t.slug) for t in p.tags]
        
        image_url = None
        if p.images:
            image_url = p.images[0].file_path or p.images[0].url
            
        items.append(
            PlaceListItemDTO(
                id=int(p.id),
                title=p.title,
                lat=p.coordinates.lat,
                lng=p.coordinates.lng,
                category=category_dto,
                tags=tags_dto,
                is_featured=p.is_featured,
                average_rating=p.average_rating,
                reviews_count=p.reviews_count,
                image_url=image_url,
            )
        )
    return items


def get_place_detail_uc(repo: PlaceRepository, place_id: int) -> PlaceDetailDTO:
    p = repo.get_place(place_id)
    if p is None or p.coordinates is None:
        raise ValueError("Place not found or has no coordinates")
    
    repo.increment_views_count(place_id)

    imgs = []
    for img in sorted(p.images, key=lambda i: i.position):
        imgs.append(PlaceImageDTO(
            id=img.id, 
            url=img.file_path or img.url or "", 
            caption=img.caption, 
            position=img.position
        ))
    
    category_dto = None
    if p.category:
        category_dto = CategoryDTO(id=p.category.id, name=p.category.name, slug=p.category.slug, icon=p.category.icon, color=p.category.color)
    
    tags_dto = [TagDTO(id=t.id, name=t.name, slug=t.slug) for t in p.tags]
    
    reviews_dto = []
    for review in p.reviews:
        reviews_dto.append(PlaceReviewDTO(
            id=review.id,
            user_id=review.user_id,
            username="Unknown User",
            title=review.title,
            text=review.text,
            rating=review.rating,
            created_at=review.created_at
        ))

    return PlaceDetailDTO(
        id=int(p.id),
        title=p.title,
        description_short=p.description_short,
        description_long=p.description_long,
        lat=p.coordinates.lat,
        lng=p.coordinates.lng,
        imgs=imgs,
        category=category_dto,
        tags=tags_dto,
        difficulty=p.difficulty,
        duration_hours=p.duration_hours,
        price_range=p.price_range,
        is_featured=p.is_featured,
        created_at=p.created_at,
        updated_at=p.updated_at,
        views_count=p.views_count,
        likes_count=p.likes_count,
        average_rating=p.average_rating,
        reviews=reviews_dto,
    )


def import_place_from_json_uc(repo: PlaceRepository, payload: Dict[str, Any]) -> int:
    from domain.entities import Place, Coordinates, Category, Tag

    coords = payload.get("coordinates") or {}
    
    category_data = payload.get("category")
    category_entity = None
    if category_data:
        category_entity = Category(name=category_data.get("name"), slug=category_data.get("slug"))
    
    tags_data = payload.get("tags") or []
    tags_entities = [Tag(name=t.get("name"), slug=t.get("slug")) for t in tags_data]

    place = Place(
        title=payload.get("title", ""),
        description_short=payload.get("description_short", ""),
        description_long=payload.get("description_long", ""),
        coordinates=Coordinates(
            lat=float(coords.get("lat", 0.0)),
            lng=float(coords.get("lng", 0.0)),
        )
        if ("lat" in coords and "lng" in coords)
        else None,
        category=category_entity,
        tags=tags_entities,
        difficulty=payload.get("difficulty", ""),
        duration_hours=payload.get("duration_hours"),
        price_range=payload.get("price_range", ""),
        is_active=payload.get("is_active", True),
        is_featured=payload.get("is_featured", False),
    )
    place = repo.save_place(place)

    imgs = payload.get("imgs") or []
    if imgs:
        repo.add_place_images(place.id, imgs)

    return int(place.id)


def get_all_categories_uc(repo: PlaceRepository) -> List[CategoryDTO]:
    categories = repo.get_all_categories()
    return [CategoryDTO(id=c.id, name=c.name, slug=c.slug, icon=c.icon, color=c.color) for c in categories]


def get_all_tags_uc(repo: PlaceRepository) -> List[TagDTO]:
    tags = repo.get_all_tags()
    return [TagDTO(id=t.id, name=t.name, slug=t.slug) for t in tags]


def add_review_uc(repo: PlaceRepository, place_id: int, user_id: int, title: str, text: str, rating: int) -> PlaceReviewDTO:
    review = repo.add_review(place_id, user_id, title, text, rating)
    return PlaceReviewDTO(
        id=review.id,
        user_id=review.user_id,
        username="Unknown User", # TODO: Fetch actual username
        title=review.title,
        text=review.text,
        rating=review.rating,
        created_at=review.created_at
    )


def add_rating_uc(repo: PlaceRepository, place_id: int, user_id: int, rating: int):
    place_rating = repo.add_rating(place_id, user_id, rating)
    return {"id": place_rating.id, "rating": place_rating.rating}


def add_like_uc(repo: PlaceRepository, place_id: int, user_id: Optional[int], ip_address: Optional[str]):
    repo.add_like(place_id, user_id, ip_address)
    return {"status": "ok"}


def remove_like_uc(repo: PlaceRepository, place_id: int, user_id: Optional[int], ip_address: Optional[str]):
    repo.remove_like(place_id, user_id, ip_address)
    return {"status": "ok"}


def is_liked_by_user_uc(repo: PlaceRepository, place_id: int, user_id: Optional[int], ip_address: Optional[str]) -> bool:
    return repo.is_liked_by_user(place_id, user_id, ip_address)
