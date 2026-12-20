from django.contrib import admin

from .models import Developer


@admin.register(Developer)
class DeveloperAdmin(admin.ModelAdmin):
    list_display = ["title", "user", "looking_for_a_job", "hidden_from_directory", "modified"]
    list_filter = ["looking_for_a_job", "hidden_from_directory", "status"]
    search_fields = ["title", "description", "user__username"]
    actions = ["hide_from_directory", "show_in_directory"]

    @admin.action(description="Hide selected profiles from the directory (noindex)")
    def hide_from_directory(self, request, queryset):
        queryset.update(hidden_from_directory=True)

    @admin.action(description="Show selected profiles in the directory")
    def show_in_directory(self, request, queryset):
        queryset.update(hidden_from_directory=False)
