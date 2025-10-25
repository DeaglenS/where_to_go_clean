
from domain.entities import Place as DPlace, PlaceImage as DPlaceImage, Coordinates, Category as DCategory, Tag as DTag, PlaceReview as DPlaceReview, PlaceRating as DPlaceRating
from .models import Place as ORMPlace, Category as ORMCategory, Tag as ORMTag, PlaceReview as ORMPlaceReview, PlaceRating as ORMPlaceRating


def to_domain_category(category: ORMCategory) -> DCategory:
    return DCategory(
        id=category.id,
        name=category.name,
        slug=category.slug,
        description=category.description,
        icon=category.icon,
        color=category.color,
    )


def to_domain_tag(tag: ORMTag) -> DTag:
    return DTag(
        id=tag.id,
        name=tag.name,
        slug=tag.slug,
    )


def to_domain_review(review: ORMPlaceReview) -> DPlaceReview:
    return DPlaceReview(
        id=review.id,
        user_id=review.user.id,
        title=review.title,
        text=review.text,
        rating=review.rating,
        is_approved=review.is_approved,
        created_at=review.created_at,
        updated_at=review.updated_at,
    )


def to_domain_place_rating(rating: ORMPlaceRating) -> DPlaceRating:
    return DPlaceRating(
        id=rating.id,
        user_id=rating.user.id,
        rating=rating.rating,
        created_at=rating.created_at,
    )


def to_domain(place: ORMPlace) -> DPlace:
    coords = None
    if place.lat is not None and place.lng is not None:
        coords = Coordinates(lat=place.lat, lng=place.lng)
    
    images = [
        DPlaceImage(
            id=img.id,
            url=img.original_url or None,
            file_path=(img.image.url if img.image else None),
            position=img.position,
            caption=img.caption,
        )
        for img in place.images.all().order_by("position", "id")
    ]
    
    category = None
    if place.category:
        category = to_domain_category(place.category)
    
    tags = [to_domain_tag(tag) for tag in place.tags.all()]
    
    reviews = []
    for review_orm in place.reviews.all():
        reviews.append(to_domain_review(review_orm))
    
    return DPlace(
        id=place.id,
        title=place.title,
        slug=place.slug,
        description_short=place.description_short,
        description_long=place.description_long,
        coordinates=coords,
        images=images,
        category=category,
        tags=tags,
        difficulty=place.difficulty,
        duration_hours=place.duration_hours,
        price_range=place.price_range,
        is_active=place.is_active,
        is_featured=place.is_featured,
        created_at=place.created_at,
        updated_at=place.updated_at,
        views_count=place.views_count,
        likes_count=place.likes_count,
        average_rating=place.avg_rating if hasattr(place, 'avg_rating') else 0.0,
        reviews_count=place.reviews_count if hasattr(place, 'reviews_count') else 0,
        reviews=reviews,
    )
