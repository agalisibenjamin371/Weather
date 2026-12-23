from django.contrib import admin
from .models import WeatherSearch

@admin.register(WeatherSearch)
class WeatherSearchAdmin(admin.ModelAdmin):
    list_display = ('location_name', 'country', 'temperature', 'condition', 'searched_at')
    list_filter = ('country', 'condition', 'searched_at')
    search_fields = ('search_term', 'location_name', 'country')
