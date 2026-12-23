from django.shortcuts import render
from .models import WeatherSearch
from .services import LocationNotFound, WeatherServiceError, fetch_weather

def index(request):
    query = ''
    result = None
    error = None

    if request.method == 'POST':
        query = request.POST.get('city', '').strip()
        if not query:
            error = 'Enter a country or location to search.'
        else:
            try:
                weather = fetch_weather(query)
            except LocationNotFound:
                error = f'No weather location was found for “{query}”. Try a city or a more specific name.'
            except WeatherServiceError:
                error = 'The weather service is temporarily unavailable. Please try again.'
            else:
                result = WeatherSearch.objects.create(search_term=query, **weather)

    return render(request, 'index.html', {'query': query, 'result': result, 'error': error})
