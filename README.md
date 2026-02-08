# Friday Voice Assistant

A Flask-based voice assistant with a web UI that supports speech recognition, text-to-speech, weather, news, reminders, timers, jokes, and time/date queries.

## Features
- Voice recognition via microphone input
- Text-to-speech responses
- Weather lookup (OpenWeather)
- News headlines (NewsAPI)
- Reminders and timers
- Joke, time, and date commands
- Web dashboard with quick commands and history

## Tech Stack
- Python + Flask
- SpeechRecognition + PyAudio
- pyttsx3 (offline TTS)
- Requests
- Bootstrap UI

## Setup
1. Create and activate a virtual environment
2. Install dependencies

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Configuration
Create a `.env` file in the project root:

```dotenv
SECRET_KEY=your-secret-key
OPENWEATHER_API_KEY=your-openweather-key
NEWS_API_KEY=your-newsapi-key
FLASK_ENV=development
```

Notes:
- `OPENWEATHER_API_KEY` and `NEWS_API_KEY` are required for weather and news.
- `DEFAULT_CITY` is configured in `config.py`.

## Run
```powershell
python app.py
```

The app listens on `http://0.0.0.0:5000` by default.

## Usage
- Click the microphone to speak.
- Or type a command in the text box.

Example commands:
- �What is the weather in Mumbai?�
- �Tell me the news�
- �Remind me to drink water in 10 minutes�
- �Set a 5 minute timer�
- �Tell me a joke�
- �What time is it?�
- �What day is it?�

## API Endpoints
- `GET /` Web UI
- `POST /listen` Capture voice input and process command
- `POST /command` Process a text command
- `POST /speak` Speak a given text
- `GET /reminders` List active reminders
- `GET /timers` List active timers
- `GET /health` Health and API key status

## Project Structure
- `app.py` Flask app and command processing
- `config.py` App configuration
- `services/` Speech, weather, news, and reminder services
- `templates/` HTML templates
- `static/` CSS, JS, and audio assets

## Troubleshooting
- If microphone input fails, ensure your system microphone permissions are enabled.
- `PyAudio` may require system audio drivers or build tools on some platforms.
