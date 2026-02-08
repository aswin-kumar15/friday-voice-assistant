import requests
from config import Config

class NewsService:
    def __init__(self):
        self.api_key = Config.NEWS_API_KEY
        self.base_url = "https://newsapi.org/v2/top-headlines"
    
    def get_headlines(self, category='general', country='in', limit=5):
        if not self.api_key:
            return {
                'success': False,
                'message': 'News API key not configured. Please add NEWS_API_KEY to .env file.'
            }
        
        try:
            params = {
                'apiKey': self.api_key,
                'country': country,
                'category': category,
                'pageSize': limit
            }
            
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if data['status'] != 'ok':
                return {
                    'success': False,
                    'message': 'Failed to fetch news'
                }
            
            articles = data.get('articles', [])
            
            if not articles:
                return {
                    'success': False,
                    'message': 'No news articles found'
                }
            
            headlines = []
            for article in articles[:limit]:
                headlines.append({
                    'title': article['title'],
                    'source': article['source']['name'],
                    'url': article['url']
                })
            
            message = f"Here are the top {len(headlines)} {category} headlines: "
            for i, headline in enumerate(headlines, 1):
                message += f"Number {i}: {headline['title']}. "
            
            return {
                'success': True,
                'headlines': headlines,
                'message': message,
                'category': category
            }
            
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'message': f'Error fetching news: {str(e)}'
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'Unexpected error: {str(e)}'
            }