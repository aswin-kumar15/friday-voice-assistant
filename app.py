from flask import Flask, render_template, request, jsonify, session
from config import Config
from services.speech_service import SpeechService
from services.weather_service import WeatherService
from services.news_service import NewsService
from services.reminder_service import ReminderService
import secrets
import random
from datetime import datetime

app = Flask(__name__)
app.config.from_object(Config)
speech_service = SpeechService()
weather_service = WeatherService()
news_service = NewsService()
reminder_service = ReminderService()

JOKES = [
    "Why don't scientists trust atoms? Because they make up everything!",
    "Why did the scarecrow win an award? He was outstanding in his field!",
    "Why don't eggs tell jokes? They'd crack each other up!",
    "What do you call a fake noodle? An impasta!",
    "Why did the bicycle fall over? It was two tired!",
    "What do you call a bear with no teeth? A gummy bear!",
    "Why can't your nose be 12 inches long? Because then it would be a foot!",
    "What did one ocean say to the other ocean? Nothing, they just waved!",
]

def process_command(text):
    text_lower = text.lower()
    
    if any(word in text_lower for word in ['weather', 'temperature', 'forecast']):
        city = None
        if ' in ' in text_lower:
            parts = text_lower.split(' in ')
            if len(parts) > 1:
                city = parts[1].split()[0].capitalize()
        
        weather = weather_service.get_weather(city)
        return {
            'action': 'weather',
            'data': weather,
            'speak': weather.get('message', 'Could not fetch weather')
        }
    
    elif any(word in text_lower for word in ['news', 'headlines', 'latest news']):
        category = 'general'
        if 'technology' in text_lower or 'tech' in text_lower:
            category = 'technology'
        elif 'sports' in text_lower:
            category = 'sports'
        elif 'business' in text_lower:
            category = 'business'
        
        news = news_service.get_headlines(category=category, limit=3)
        return {
            'action': 'news',
            'data': news,
            'speak': news.get('message', 'Could not fetch news')
        }
    
    elif 'remind me' in text_lower or 'set reminder' in text_lower:
        words = text_lower.split()
        minutes = 5 
        
        for i, word in enumerate(words):
            if word.isdigit():
                minutes = int(word)
                break
        
        reminder_text = text.replace('remind me', '').replace('set reminder', '').strip()
        
        result = reminder_service.set_reminder(reminder_text, minutes)
        return {
            'action': 'reminder',
            'data': result,
            'speak': result['message']
        }
    elif 'timer' in text_lower or 'set timer' in text_lower:
        words = text_lower.split()
        minutes = 1
        
        for i, word in enumerate(words):
            if word.isdigit():
                minutes = int(word)
                break
        
        result = reminder_service.set_timer(minutes)
        return {
            'action': 'timer',
            'data': result,
            'speak': result['message']
        }
    
    elif any(word in text_lower for word in ['joke', 'funny', 'laugh']):
        joke = random.choice(JOKES)
        return {
            'action': 'joke',
            'data': {'joke': joke},
            'speak': joke
        }
    
    elif any(word in text_lower for word in ['time', 'what time', 'current time']):
        current_time = datetime.now().strftime('%I:%M %p')
        return {
            'action': 'time',
            'data': {'time': current_time},
            'speak': f'The current time is {current_time}'
        }
    
    elif any(word in text_lower for word in ['date', 'what day', 'today']):
        current_date = datetime.now().strftime('%B %d, %Y')
        day = datetime.now().strftime('%A')
        return {
            'action': 'date',
            'data': {'date': current_date, 'day': day},
            'speak': f'Today is {day}, {current_date}'
        }
    
    elif any(word in text_lower for word in ['hello', 'hi', 'hey']):
        greetings = [
            "Hello! How can I help you today?",
            "Hi there! What can I do for you?",
            "Hey! I'm here to assist you.",
        ]
        greeting = random.choice(greetings)
        return {
            'action': 'greeting',
            'data': {},
            'speak': greeting
        }
    
    else:
        return {
            'action': 'unknown',
            'data': {},
            'speak': f'I heard you say: {text}. I can help with weather, news, reminders, timers, jokes, and telling the time!'
        }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/listen', methods=['POST'])
def listen():
    try:
        result = speech_service.listen()
        
        if result['success']:
            response = process_command(result['text'])
            
            return jsonify({
                'success': True,
                'text': result['text'],
                'response': response
            })
        else:
            return jsonify({
                'success': False,
                'error': result['error']
            })
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/speak', methods=['POST'])
def speak():
    try:
        data = request.get_json()
        text = data.get('text', '')
        
        if not text:
            return jsonify({'success': False, 'error': 'No text provided'}), 400
        
        speech_service.speak(text)
        
        return jsonify({'success': True})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/command', methods=['POST'])
def command():
    try:
        data = request.get_json()
        text = data.get('text', '')
        
        if not text:
            return jsonify({'success': False, 'error': 'No text provided'}), 400
        
        response = process_command(text)
        
        return jsonify({
            'success': True,
            'text': text,
            'response': response
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/reminders', methods=['GET'])
def get_reminders():
    return jsonify(reminder_service.get_reminders())

@app.route('/timers', methods=['GET'])
def get_timers():
    return jsonify(reminder_service.get_timers())

@app.route('/health')
def health():
    return jsonify({
        'status': 'healthy',
        'weather_api': bool(Config.OPENWEATHER_API_KEY),
        'news_api': bool(Config.NEWS_API_KEY)
    })

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🎤 Voice-Activated Personal Assistant")
    print("="*60)
    print(f"Server running on http://localhost:5003")
    print("\nFeatures:")
    print("  Speech Recognition")
    print("  Text-to-Speech")
    print("  Weather Reports")
    print("  News Headlines")
    print("  Reminders & Timers")
    print("  Jokes & General Queries")
    print("="*60 + "\n")
    
    app.run(debug=Config.DEBUG, port=5003, threaded=True)