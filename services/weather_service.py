import requests
from config import Config

class WeatherService:
    def __init__(self):
        self.api_key = Config.OPENWEATHER_API_KEY
        self.base_url = "https://api.openweathermap.org/data/2.5/weather"
    
    def get_weather(self, city=None):
        if not self.api_key:
            return {
                'success': False,
                'message': 'Weather API key not configured. Please add OPENWEATHER_API_KEY to .env file.'
            }
        
        city = city or Config.DEFAULT_CITY
        
        try:
            params = {
                'q': city,
                'appid': self.api_key,
                'units': 'metric'  
            }
            
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            weather_info = {
                'success': True,
                'city': data['name'],
                'country': data['sys']['country'],
                'temperature': round(data['main']['temp']),
                'feels_like': round(data['main']['feels_like']),
                'description': data['weather'][0]['description'],
                'humidity': data['main']['humidity'],
                'wind_speed': round(data['wind']['speed'] * 3.6, 1),
            }
            
            weather_info['message'] = (
                f"The weather in {weather_info['city']} is {weather_info['description']}. "
                f"The temperature is {weather_info['temperature']} degrees Celsius, "
                f"and it feels like {weather_info['feels_like']} degrees. "
                f"Humidity is {weather_info['humidity']} percent."
            )
            
            return weather_info
            
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'message': f'Error fetching weather: {str(e)}'
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'Unexpected error: {str(e)}'
            }