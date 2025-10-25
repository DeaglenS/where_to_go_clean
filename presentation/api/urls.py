
from django.urls import path
from .views import index_view, places_geojson_view, place_detail_view, categories_list_view, tags_list_view, place_reviews_view, place_ratings_view, place_like_view

urlpatterns = [
    path('', index_view, name='index'),
    path('api/places/', places_geojson_view, name='places-geojson'),
    path('api/places/<int:place_id>/', place_detail_view, name='place-detail'),
    path('api/categories/', categories_list_view, name='categories-list'),
    path('api/tags/', tags_list_view, name='tags-list'),
    path('api/places/<int:place_id>/reviews/', place_reviews_view, name='place-reviews'),
    path('api/places/<int:place_id>/ratings/', place_ratings_view, name='place-ratings'),
    path('api/places/<int:place_id>/like/', place_like_view, name='place-like'),
    path('places/<int:place_id>/', place_detail_view, name='place-detail-compat'),
]
