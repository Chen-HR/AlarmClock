"""
# file: ./alarmclock/Device/Melody.py
"""
import micropython_esp32_lib.Device.Speaker as Speaker

# Define a simple "Digital Alarm" melody
# High pitched, rapid beeps
_E5 = Speaker.Equal.E5
_C5 = Speaker.Equal.C5
_G4 = Speaker.Equal.G4
_Q = 0.0  # Quiet

ALARM_TUNE: list[Speaker.NoteEvent] = [
    Speaker.NoteEvent(_E5, 0.8, 100),
    Speaker.NoteEvent(Speaker.Temperament.QUIET, 0, 50),
    Speaker.NoteEvent(_E5, 0.8, 100),
    Speaker.NoteEvent(Speaker.Temperament.QUIET, 0, 50),
    Speaker.NoteEvent(_E5, 0.8, 100),
    Speaker.NoteEvent(Speaker.Temperament.QUIET, 0, 200),
    
    Speaker.NoteEvent(_C5, 0.8, 100),
    Speaker.NoteEvent(Speaker.Temperament.QUIET, 0, 50),
    Speaker.NoteEvent(_G4, 0.8, 300),
    Speaker.NoteEvent(Speaker.Temperament.QUIET, 0, 400),
]