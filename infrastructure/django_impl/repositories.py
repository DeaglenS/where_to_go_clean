
from typing import List, Optional, Dict, Any
from urllib.request import urlopen, Request
from urllib.parse import urlsplit
from django.core.files.base import ContentFile
from django.db import transaction
from django.db.models import Q, Count, Avg
from django.core.exceptions import ObjectDoesNotExist
from domain.entities import Place as DPlace, Coordinates, Category as DCategory, Tag as DTag, PlaceReview as DPlaceReview, PlaceRating as DPlaceRating
from domain.repositories import PlaceRepository
from .models import Place, PlaceImage, Category, Tag, PlaceRating, PlaceReview, PlaceVisit, PlaceLike
from .mappers import to_domain, to_domain_category, to_domain_tag, to_domain_review, to_domain_place_rating
from django.contrib.auth.models import User
from django.utils.text import slugify


class DjangoPlaceRepository(PlaceRepository):
    def list_places(self, filters: Optional[Dict[str, Any]] = None, search: Optional[str] = None, page: int = 1, page_size: int = 10) -> List[DPlace]:
        qs = Place.objects.prefetch_related("images", "category", "tags").annotate(
            likes_count=Count('likes', distinct=True),
            reviews_count=Count('reviews', distinct=True),
            avg_rating=Avg('ratings__rating')
        ).filter(is_active=True).order_by("-is_featured", "-created_at", "title")
        
        if filters:
            if "category_slug" in filters:
                qs = qs.filter(category__slug=filters["category_slug"])
            if "tag_slug" in filters:
                qs = qs.filter(tags__slug=filters["tag_slug"])
            if "difficulty" in filters:
                qs = qs.filter(difficulty=filters["difficulty"])
            if "price_range" in filters:
                qs = qs.filter(price_range=filters["price_range"])
            if "is_featured" in filters:
                qs = qs.filter(is_featured=filters["is_featured"])
        
        if search:
            qs = qs.filter(
                Q(title__icontains=search) |
                Q(description_short__icontains=search) |
                Q(description_long__icontains=search)
            )
            
        start = (page - 1) * page_size
        end = start + page_size
        qs = qs[start:end]
        
        return [to_domain(p) for p in qs]

    def get_place(self, place_id: int) -> Optional[DPlace]:
        try:
            p = Place.objects.prefetch_related("images", "category", "tags", "reviews__user", "ratings").annotate(
                likes_count=Count('likes', distinct=True),
                reviews_count=Count('reviews', distinct=True),
                avg_rating=Avg('ratings__rating')
            ).get(pk=place_id)
        except Place.DoesNotExist:
            return None
        return to_domain(p)

    @transaction.atomic
    def save_place(self, place: DPlace) -> DPlace:
        category_obj = None
        if place.category and place.category.id:
            category_obj = Category.objects.get(pk=place.category.id)
        elif place.category and place.category.name:
            category_obj, _ = Category.objects.get_or_create(name=place.category.name, defaults={'slug': slugify(place.category.name)})

        obj, _created = Place.objects.get_or_create(
            title=place.title,
            defaults=dict(
                description_short=place.description_short,
                description_long=place.description_long,
                lat=(place.coordinates.lat if place.coordinates else None),
                lng=(place.coordinates.lng if place.coordinates else None),
                category=category_obj,
                difficulty=place.difficulty,
                duration_hours=place.duration_hours,
                price_range=place.price_range,
                is_active=place.is_active,
                is_featured=place.is_featured,
                views_count=place.views_count,
                likes_count=place.likes_count,
            ),
        )
        # Update fields on subsequent calls
        obj.description_short = place.description_short
        obj.description_long = place.description_long
        if place.coordinates:
            obj.lat = place.coordinates.lat
            obj.lng = place.coordinates.lng
        obj.category = category_obj
        obj.difficulty = place.difficulty
        obj.duration_hours = place.duration_hours
        obj.price_range = place.price_range
        obj.is_active = place.is_active
        obj.is_featured = place.is_featured
        obj.views_count = place.views_count
        obj.likes_count = place.likes_count
        obj.save()
        
        if place.tags is not None:
            obj.tags.clear()
            for tag_data in place.tags:
                tag_obj, _ = Tag.objects.get_or_create(name=tag_data.name, defaults={'slug': slugify(tag_data.name)})
                obj.tags.add(tag_obj)
        
        return to_domain(obj)

    @transaction.atomic
    def add_place_images(self, place_id: int, image_urls: list[str]) -> None:
        place = Place.objects.get(pk=place_id)
        start_pos = place.images.count()
        for idx, url in enumerate(image_urls, start=start_pos):
            content, filename = _download_image(url)
            img = PlaceImage(place=place, position=idx, original_url=url)
            if content:
                img.image.save(filename, content, save=False)
            img.save()

    def get_all_categories(self) -> List[DCategory]:
        return [to_domain_category(c) for c in Category.objects.all()]

    def get_all_tags(self) -> List[DTag]:
        return [to_domain_tag(t) for t in Tag.objects.all()]

    @transaction.atomic
    def add_review(self, place_id: int, user_id: int, title: str, text: str, rating: int) -> DPlaceReview:
        place = Place.objects.get(pk=place_id)
        user = User.objects.get(pk=user_id)
        review = PlaceReview.objects.create(
            place=place,
            user=user,
            title=title,
            text=text,
            rating=rating
        )
        return to_domain_review(review)

    @transaction.atomic
    def add_rating(self, place_id: int, user_id: int, rating: int) -> DPlaceRating:
        place = Place.objects.get(pk=place_id)
        user = User.objects.get(pk=user_id)
        place_rating, created = PlaceRating.objects.update_or_create(
            place=place,
            user=user,
            defaults={'rating': rating}
        )
        return to_domain_place_rating(place_rating)

    def increment_views_count(self, place_id: int) -> None:
        try:
            place = Place.objects.get(pk=place_id)
            place.views_count += 1
            place.save(update_fields=['views_count'])
        except Place.DoesNotExist:
            pass

    @transaction.atomic
    def add_like(self, place_id: int, user_id: Optional[int], ip_address: Optional[str]) -> None:
        place = Place.objects.get(pk=place_id)
        if user_id:
            user = User.objects.get(pk=user_id)
            PlaceLike.objects.get_or_create(place=place, user=user)
        elif ip_address:
            PlaceLike.objects.get_or_create(place=place, ip_address=ip_address)

    @transaction.atomic
    def remove_like(self, place_id: int, user_id: Optional[int], ip_address: Optional[str]) -> None:
        place = Place.objects.get(pk=place_id)
        if user_id:
            user = User.objects.get(pk=user_id)
            PlaceLike.objects.filter(place=place, user=user).delete()
        elif ip_address:
            PlaceLike.objects.filter(place=place, ip_address=ip_address).delete()

    def is_liked_by_user(self, place_id: int, user_id: Optional[int], ip_address: Optional[str]) -> bool:
        place = Place.objects.get(pk=place_id)
        if user_id:
            user = User.objects.get(pk=user_id)
            return PlaceLike.objects.filter(place=place, user=user).exists()
        elif ip_address:
            return PlaceLike.objects.filter(place=place, ip_address=ip_address).exists()
        return False

def _download_image(url: str):
    try:
        req = Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; WhereToGo/1.0)"})
        with urlopen(req, timeout=20) as resp:
            data = resp.read()
        filename = urlsplit(url).path.split("/")[-1] or "image.jpg"
        return ContentFile(data), filename
    except Exception:
        filename = urlsplit(url).path.split("/")[-1] or "image.jpg"
        return None, filename
