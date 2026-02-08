import speech_recognition as sr
import pyttsx3
import threading
from config import Config

class SpeechService:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.engine = pyttsx3.init()
        
        self.engine.setProperty('rate', Config.SPEECH_RATE)
        self.engine.setProperty('volume', Config.SPEECH_VOLUME)
        
        voices = self.engine.getProperty('voices')
        for voice in voices:
            if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                self.engine.setProperty('voice', voice.id)
                break
    
    def listen(self, timeout=5, phrase_time_limit=10):
        try:
            with sr.Microphone() as source:
                print("Listening...")
                
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                audio = self.recognizer.listen(
                    source, 
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit
                )
                
                print("Recognizing...")
                
                text = self.recognizer.recognize_google(audio)
                
                print(f"Recognized: {text}")
                
                return {
                    'success': True,
                    'text': text,
                    'error': None
                }
                
        except sr.WaitTimeoutError:
            return {
                'success': False,
                'text': '',
                'error': 'No speech detected. Please try again.'
            }
        except sr.UnknownValueError:
            return {
                'success': False,
                'text': '',
                'error': 'Could not understand audio. Please speak clearly.'
            }
        except sr.RequestError as e:
            return {
                'success': False,
                'text': '',
                'error': f'Speech recognition service error: {str(e)}'
            }
        except Exception as e:
            return {
                'success': False,
                'text': '',
                'error': f'Error: {str(e)}'
            }
    
    def speak(self, text):
        try:
            print(f"Speaking: {text}")
            self.engine.say(text)
            self.engine.runAndWait()
            return {'success': True}
        except Exception as e:
            print(f"TTS Error: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def speak_async(self, text):
        thread = threading.Thread(target=self.speak, args=(text,))
        thread.daemon = True
        thread.start()
    
    def get_available_voices(self):
        voices = self.engine.getProperty('voices')
        return [
            {
                'id': voice.id,
                'name': voice.name,
                'languages': voice.languages
            }
            for voice in voices
        ]
    
    def set_voice(self, voice_id):
        try:
            self.engine.setProperty('voice', voice_id)
            return {'success': True}
        except Exception as e:
            return {'success': False, 'error': str(e)}