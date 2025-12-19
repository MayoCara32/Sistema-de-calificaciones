from django.contrib import admin
from .models import Course, Review

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("name", "is_active")
    list_editable = ("is_active",)
    search_fields = ("name",)

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("created_at", "course", "rating", "display_name", "approved")
    list_filter = ("approved", "course", "created_at")
    search_fields = ("display_name", "comment")
    actions = ("approve_selected",)

    @admin.action(description="Aprobar seleccionadas")
    def approve_selected(self, request, queryset):
        queryset.update(approved=True)
