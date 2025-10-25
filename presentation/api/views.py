
from typing import Dict, Any, List, Optional
from django.http import JsonResponse, HttpRequest, HttpResponse, HttpResponseBadRequest, HttpResponseForbidden, Http404
from django.shortcuts import render, get_object_or_404
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
import json
from infrastructure.django_impl.repositories import DjangoPlaceRepository
from application.use_cases import (
    list_places_uc,
    get_place_detail_uc,
    get_all_categories_uc,
    get_all_tags_uc,
    add_review_uc,
    add_rating_uc,
    add_like_uc,
    remove_like_uc,
    is_liked_by_user_uc,
)
from django.core.exceptions import ObjectDoesNotExist


def index_view(request: HttpRequest) -> HttpResponse:
    return render(request, "index.html")

def _feature(item) -> Dict[str, Any]:
    return {
        "type": "Feature",
        "geometry": {"type": "Point", "coordinates": [item.lng, item.lat]},
        "properties": {
            "title": item.title,
            "id": item.id,
            "category_slug": item.category.slug if item.category else None,
            "tags": [t.slug for t in item.tags],
            "is_featured": item.is_featured,
            "average_rating": item.average_rating,
            "reviews_count": item.reviews_count,
            "image_url": item.image_url,
        },
    }

def places_geojson_view(request: HttpRequest) -> JsonResponse:
    repo = DjangoPlaceRepository()
    
    filters = {
        "category_slug": request.GET.get("category"),
        "tag_slug": request.GET.get("tag"),
        "difficulty": request.GET.get("difficulty"),
        "price_range": request.GET.get("price_range"),
        "is_featured": request.GET.get("is_featured") == "true",
    }
    filters = {k: v for k, v in filters.items() if v is not None}
    
    search_query = request.GET.get("search")
    page = int(request.GET.get("page", 1))
    page_size = int(request.GET.get("page_size", 10))
    
    items = list_places_uc(repo, filters=filters, search=search_query, page=page, page_size=page_size)
    fc = {"type": "FeatureCollection", "features": [_feature(it) for it in items]}
    return JsonResponse(fc, json_dumps_params={"ensure_ascii": False})


def place_detail_view(request: HttpRequest, place_id: int) -> JsonResponse:
    repo = DjangoPlaceRepository()
    try:
        dto = get_place_detail_uc(repo, place_id)
    except ValueError:
        raise Http404("Place not found")
        
    payload = {
        "id": dto.id,
        "title": dto.title,
        "description_short": dto.description_short,
        "description_long": dto.description_long,
        "coordinates": {"lat": dto.lat, "lng": dto.lng},
        "imgs": [{
            "id": img.id,
            "url": img.url,
            "caption": img.caption,
            "position": img.position
        } for img in dto.imgs],
        "category": {
            "id": dto.category.id,
            "name": dto.category.name,
            "slug": dto.category.slug,
            "icon": dto.category.icon,
            "color": dto.category.color,
        } if dto.category else None,
        "tags": [{
            "id": t.id,
            "name": t.name,
            "slug": t.slug
        } for t in dto.tags],
        "difficulty": dto.difficulty,
        "duration_hours": dto.duration_hours,
        "price_range": dto.price_range,
        "is_featured": dto.is_featured,
        "created_at": dto.created_at.isoformat() if dto.created_at else None,
        "updated_at": dto.updated_at.isoformat() if dto.updated_at else None,
        "views_count": dto.views_count,
        "likes_count": dto.likes_count,
        "average_rating": dto.average_rating,
        "reviews": [{
            "id": r.id,
            "user_id": r.user_id,
            "username": r.username,
            "title": r.title,
            "text": r.text,
            "rating": r.rating,
            "created_at": r.created_at.isoformat()
        } for r in dto.reviews],
    }
    return JsonResponse(payload, json_dumps_params={"ensure_ascii": False})


def categories_list_view(request: HttpRequest) -> JsonResponse:
    repo = DjangoPlaceRepository()
    categories = get_all_categories_uc(repo)
    payload = [
        {
            "id": c.id,
            "name": c.name,
            "slug": c.slug,
            "description": c.description,
            "icon": c.icon,
            "color": c.color,
        } for c in categories
    ]
    return JsonResponse(payload, safe=False, json_dumps_params={"ensure_ascii": False})


def tags_list_view(request: HttpRequest) -> JsonResponse:
    repo = DjangoPlaceRepository()
    tags = get_all_tags_uc(repo)
    payload = [
        {
            "id": t.id,
            "name": t.name,
            "slug": t.slug,
        } for t in tags
    ]
    return JsonResponse(payload, safe=False, json_dumps_params={"ensure_ascii": False})


@csrf_exempt
@require_http_methods(["POST", "GET"])
def place_reviews_view(request: HttpRequest, place_id: int) -> JsonResponse:
    repo = DjangoPlaceRepository()
    if request.method == "POST":
        if not request.user.is_authenticated:
            return HttpResponseForbidden("Authentication required")
        try:
            data = json.loads(request.body)
            title = data.get("title")
            text = data.get("text")
            rating = data.get("rating")
            if not all([title, text, rating]):
                return HttpResponseBadRequest("Missing required fields")
            
            review = add_review_uc(repo, place_id, request.user.id, title, text, rating)
            return JsonResponse({"status": "ok", "review_id": review.id}, status=201)
        except json.JSONDecodeError:
            return HttpResponseBadRequest("Invalid JSON")
    elif request.method == "GET":
        try:
            dto = get_place_detail_uc(repo, place_id)
            reviews_payload = [{
                "id": r.id,
                "user_id": r.user_id,
                "username": r.username,
                "title": r.title,
                "text": r.text,
                "rating": r.rating,
                "created_at": r.created_at.isoformat()
            } for r in dto.reviews]
            return JsonResponse(reviews_payload, safe=False, json_dumps_params={"ensure_ascii": False})
        except ValueError:
            raise Http404("Place not found")


@csrf_exempt
@require_http_methods(["POST"])
def place_ratings_view(request: HttpRequest, place_id: int) -> JsonResponse:
    repo = DjangoPlaceRepository()
    if not request.user.is_authenticated:
        return HttpResponseForbidden("Authentication required")
    try:
        data = json.loads(request.body)
        rating = data.get("rating")
        if not rating:
            return HttpResponseBadRequest("Missing rating field")
        
        result = add_rating_uc(repo, place_id, request.user.id, rating)
        return JsonResponse(result)
    except json.JSONDecodeError:
        return HttpResponseBadRequest("Invalid JSON")
    except ObjectDoesNotExist:
        raise Http404("Place or user not found")


@csrf_exempt
@require_http_methods(["GET", "POST", "DELETE"])
def place_like_view(request: HttpRequest, place_id: int) -> JsonResponse:
    repo = DjangoPlaceRepository()
    user_id = request.user.id if request.user.is_authenticated else None
    ip_address = request.META.get('REMOTE_ADDR')
    
    if request.method == "POST":
        add_like_uc(repo, place_id, user_id, ip_address)
        return JsonResponse({"status": "liked"})
    elif request.method == "DELETE":
        remove_like_uc(repo, place_id, user_id, ip_address)
        return JsonResponse({"status": "unliked"})
    elif request.method == "GET":
        is_liked = is_liked_by_user_uc(repo, place_id, user_id, ip_address)
        return JsonResponse({"is_liked": is_liked})
    
    return HttpResponseBadRequest("Invalid HTTP method")
