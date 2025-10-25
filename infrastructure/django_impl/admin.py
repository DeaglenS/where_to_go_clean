
from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from django.db.models import Count, Avg
from .models import Place, PlaceImage, Category, Tag, PlaceRating, PlaceReview, PlaceVisit, PlaceLike


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "icon", "color_preview", "places_count")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}
    
    def color_preview(self, obj):
        if obj.color:
            return format_html(
                '<span style="display: inline-block; width: 20px; height: 20px; background-color: {}; border-radius: 3px;"></span>',
                obj.color
            )
        return "—"
    
    def places_count(self, obj):
        return obj.place_set.count()
    
    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            places_count=Count('place')
        )


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "places_count")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}
    
    def places_count(self, obj):
        return obj.place_set.count()


class PlaceImageInline(admin.TabularInline):
    model = PlaceImage
    extra = 1
    fields = ("preview", "image", "original_url", "caption", "position")
    readonly_fields = ("preview",)

    def preview(self, obj):
        if not obj or not obj.image:
            return "—"
        return format_html('<img src="{}" style="height:70px; width:auto; border-radius:4px;" />', obj.image.url)

    class Media:
        js = ("admin/inline_reorder.js",)


class PlaceRatingInline(admin.TabularInline):
    model = PlaceRating
    extra = 0
    readonly_fields = ("created_at",)
    fields = ("user", "rating", "created_at")


class PlaceReviewInline(admin.TabularInline):
    model = PlaceReview
    extra = 0
    readonly_fields = ("created_at", "updated_at")
    fields = ("user", "title", "rating", "is_approved", "created_at")


@admin.register(Place)
class PlaceAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "difficulty", "price_range", "is_featured", "is_active", "views_count", "likes_count_display", "average_rating_display", "reviews_count_display", "created_at")
    list_filter = ("category", "difficulty", "is_featured", "is_active", "created_at", "tags")
    search_fields = ("title", "description_short", "description_long")
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ("tags",)
    inlines = [PlaceImageInline, PlaceRatingInline, PlaceReviewInline]
    date_hierarchy = "created_at"
    readonly_fields = ("created_at", "updated_at", "views_count")
    
    fieldsets = (
        ("Основная информация", {
            "fields": ("title", "slug", "description_short", "description_long")
        }),
        ("Местоположение", {
            "fields": ("lat", "lng")
        }),
        ("Классификация", {
            "fields": ("category", "tags", "difficulty", "duration_hours", "price_range")
        }),
        ("Статус", {
            "fields": ("is_featured", "is_active")
        }),
        ("Статистика", {
            "fields": ("views_count",), # убрал likes_count так как он будет через likes_count_display
            "classes": ("collapse",)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related(
            "category", "tags", "ratings", "likes", "reviews"
        ).annotate(
            _likes_count=Count('likes', distinct=True),
            _reviews_count=Count('reviews', distinct=True),
            _avg_rating=Avg('ratings__rating')
        )
    
    def average_rating_display(self, obj):
        rating = obj._avg_rating if obj._avg_rating is not None else 0
        if rating > 0:
            stars = "★" * int(rating) + "☆" * (5 - int(rating))
            return format_html('<span title="{:.1f}">{} {:.1f}</span>', rating, stars, rating)
        return "—"
    
    def likes_count_display(self, obj):
        return obj._likes_count
    
    def reviews_count_display(self, obj):
        return obj._reviews_count


@admin.register(PlaceRating)
class PlaceRatingAdmin(admin.ModelAdmin):
    list_display = ("place", "user", "rating", "created_at")
    list_filter = ("rating", "created_at")
    search_fields = ("place__title", "user__username")
    readonly_fields = ("created_at",)


@admin.register(PlaceReview)
class PlaceReviewAdmin(admin.ModelAdmin):
    list_display = ("place", "user", "title", "rating", "is_approved", "created_at")
    list_filter = ("rating", "is_approved", "created_at")
    search_fields = ("place__title", "user__username", "title", "text")
    readonly_fields = ("created_at", "updated_at")
    actions = ["approve_reviews", "disapprove_reviews"]
    
    def approve_reviews(self, request, queryset):
        queryset.update(is_approved=True)
        self.message_user(request, f"Одобрено {queryset.count()} отзывов")
    
    def disapprove_reviews(self, request, queryset):
        queryset.update(is_approved=False)
        self.message_user(request, f"Отклонено {queryset.count()} отзывов")


@admin.register(PlaceVisit)
class PlaceVisitAdmin(admin.ModelAdmin):
    list_display = ("place", "user", "ip_address", "visited_at")
    list_filter = ("visited_at",)
    search_fields = ("place__title", "user__username", "ip_address")
    readonly_fields = ("visited_at",)
    date_hierarchy = "visited_at"


@admin.register(PlaceLike)
class PlaceLikeAdmin(admin.ModelAdmin):
    list_display = ("place", "user", "ip_address", "created_at")
    list_filter = ("created_at",)
    search_fields = ("place__title", "user__username", "ip_address")
    readonly_fields = ("created_at",)
