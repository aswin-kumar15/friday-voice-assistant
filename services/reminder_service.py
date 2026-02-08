from datetime import datetime, timedelta
import threading
import time

class ReminderService:
    def __init__(self):
        self.reminders = []
        self.timers = []
    
    def set_reminder(self, text, minutes_from_now):
        reminder_time = datetime.now() + timedelta(minutes=minutes_from_now)
        
        reminder = {
            'id': len(self.reminders) + 1,
            'text': text,
            'time': reminder_time,
            'created': datetime.now(),
            'triggered': False
        }
        
        self.reminders.append(reminder)
        thread = threading.Thread(
            target=self._trigger_reminder,
            args=(reminder,)
        )
        thread.daemon = True
        thread.start()
        
        return {
            'success': True,
            'message': f'Reminder set for {minutes_from_now} minutes from now: {text}',
            'reminder': reminder
        }
    
    def _trigger_reminder(self, reminder):
        wait_seconds = (reminder['time'] - datetime.now()).total_seconds()
        
        if wait_seconds > 0:
            time.sleep(wait_seconds)
        
        if not reminder['triggered']:
            reminder['triggered'] = True
            print(f"REMINDER: {reminder['text']}")
    
    def set_timer(self, duration_minutes):
        end_time = datetime.now() + timedelta(minutes=duration_minutes)
        
        timer = {
            'id': len(self.timers) + 1,
            'duration': duration_minutes,
            'end_time': end_time,
            'started': datetime.now(),
            'completed': False
        }
        
        self.timers.append(timer)
        
        thread = threading.Thread(
            target=self._trigger_timer,
            args=(timer,)
        )
        thread.daemon = True
        thread.start()
        
        return {
            'success': True,
            'message': f'Timer set for {duration_minutes} minutes',
            'timer': timer
        }
    
    def _trigger_timer(self, timer):
        wait_seconds = (timer['end_time'] - datetime.now()).total_seconds()
        
        if wait_seconds > 0:
            time.sleep(wait_seconds)
        
        if not timer['completed']:
            timer['completed'] = True
            print(f"TIMER COMPLETE: {timer['duration']} minutes")
    
    def get_reminders(self):
        active = [r for r in self.reminders if not r['triggered']]
        return {
            'success': True,
            'reminders': active,
            'count': len(active)
        }
    
    def get_timers(self):
        active = [t for t in self.timers if not t['completed']]
        return {
            'success': True,
            'timers': active,
            'count': len(active)
        }