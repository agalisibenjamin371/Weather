from decimal import Decimal
from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse

from .models import WeatherSearch
from .services import LocationNotFound


class WeatherSearchViewTests(TestCase):
    def setUp(self):
        self.weather = {
            'location_name': 'Nairobi',
            'country': 'Kenya',
            'country_code': 'KE',
            'latitude': -1.2864,
            'longitude': 36.8172,
            'temperature': 24.5,
            'feels_like': 25.1,
            'humidity': 61,
            'pressure': 1012.8,
            'weather_code': 2,
            'condition': 'Partly cloudy',
        }

    def test_get_displays_form_with_csrf_token(self):
        response = self.client.get(reverse('index'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="csrfmiddlewaretoken"')
        self.assertContains(response, 'Weather Finder')

    @patch('weather.views.fetch_weather')
    def test_post_fetches_and_saves_weather(self, fetch_weather):
        fetch_weather.return_value = self.weather

        response = self.client.post(reverse('index'), {'city': 'Nairobi'})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Nairobi, Kenya')
        self.assertContains(response, 'Partly cloudy')
        fetch_weather.assert_called_once_with('Nairobi')
        saved_search = WeatherSearch.objects.get()
        self.assertEqual(saved_search.search_term, 'Nairobi')
        self.assertEqual(saved_search.temperature, Decimal('24.50'))

    @patch('weather.views.fetch_weather')
    def test_post_with_empty_search_shows_error_without_lookup(self, fetch_weather):
        response = self.client.post(reverse('index'), {'city': '  '})

        self.assertContains(response, 'Enter a country or location to search.')
        fetch_weather.assert_not_called()
        self.assertEqual(WeatherSearch.objects.count(), 0)

    @patch('weather.views.fetch_weather', side_effect=LocationNotFound)
    def test_unknown_location_shows_error_without_saving(self, fetch_weather):
        response = self.client.post(reverse('index'), {'city': 'not a real place'})

        self.assertContains(response, 'No weather location was found')
        self.assertEqual(WeatherSearch.objects.count(), 0)
