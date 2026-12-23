from django.db import models

class WeatherSearch(models.Model):
    search_term = models.CharField(max_length=100)
    location_name = models.CharField(max_length=100)
    country = models.CharField(max_length=100, blank=True)
    country_code = models.CharField(max_length=2, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    temperature = models.DecimalField(max_digits=6, decimal_places=2)
    feels_like = models.DecimalField(max_digits=6, decimal_places=2)
    humidity = models.PositiveSmallIntegerField()
    pressure = models.DecimalField(max_digits=7, decimal_places=2)
    weather_code = models.PositiveIntegerField()
    condition = models.CharField(max_length=80)
    searched_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-searched_at']

    def __str__(self):
        return f'{self.location_name}, {self.country} ({self.searched_at:%Y-%m-%d %H:%M})'
