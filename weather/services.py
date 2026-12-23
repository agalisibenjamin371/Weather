import json
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import urlopen


GEOCODING_URL = 'https://geocoding-api.open-meteo.com/v1/search'
FORECAST_URL = 'https://api.open-meteo.com/v1/forecast'


class WeatherServiceError(Exception):
    pass


class LocationNotFound(WeatherServiceError):
    pass


def _get_json(url):
    try:
        with urlopen(url, timeout=8) as response:
            return json.load(response)
    except (URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
        raise WeatherServiceError from exc


def _describe_weather(code):
    descriptions = {
        0: 'Clear sky',
        1: 'Mainly clear',
        2: 'Partly cloudy',
        3: 'Overcast',
        45: 'Fog',
        48: 'Depositing rime fog',
        51: 'Light drizzle',
        53: 'Moderate drizzle',
        55: 'Dense drizzle',
        56: 'Freezing drizzle',
        57: 'Heavy freezing drizzle',
        61: 'Slight rain',
        63: 'Moderate rain',
        65: 'Heavy rain',
        66: 'Freezing rain',
        67: 'Heavy freezing rain',
        71: 'Slight snow',
        73: 'Moderate snow',
        75: 'Heavy snow',
        77: 'Snow grains',
        80: 'Slight rain showers',
        81: 'Moderate rain showers',
        82: 'Violent rain showers',
        85: 'Slight snow showers',
        86: 'Heavy snow showers',
        95: 'Thunderstorm',
        96: 'Thunderstorm with slight hail',
        99: 'Thunderstorm with heavy hail',
    }
    return descriptions.get(code, 'Unknown conditions')


def fetch_weather(search_term):
    geocoding_query = urlencode({
        'name': search_term,
        'count': 1,
        'language': 'en',
        'format': 'json',
    })
    geocoding_data = _get_json(f'{GEOCODING_URL}?{geocoding_query}')
    locations = geocoding_data.get('results', [])
    if not locations:
        raise LocationNotFound

    location = locations[0]
    forecast_query = urlencode({
        'latitude': location['latitude'],
        'longitude': location['longitude'],
        'current': 'temperature_2m,relative_humidity_2m,apparent_temperature,pressure_msl,weather_code',
        'timezone': 'auto',
    })
    forecast_data = _get_json(f'{FORECAST_URL}?{forecast_query}')

    try:
        current = forecast_data['current']
        weather_code = int(current['weather_code'])
        return {
            'location_name': location['name'],
            'country': location.get('country', ''),
            'country_code': location.get('country_code', ''),
            'latitude': location['latitude'],
            'longitude': location['longitude'],
            'temperature': current['temperature_2m'],
            'feels_like': current['apparent_temperature'],
            'humidity': current['relative_humidity_2m'],
            'pressure': current['pressure_msl'],
            'weather_code': weather_code,
            'condition': _describe_weather(weather_code),
        }
    except (KeyError, TypeError, ValueError) as exc:
        raise WeatherServiceError from exc