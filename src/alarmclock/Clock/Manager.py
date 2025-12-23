"""
# file: ./alarmclock/Clock/Manager.py
"""
import uos # type: ignore
import uasyncio as asyncio # type: ignore
import micropython_esp32_lib.System.Time as Time
import micropython_esp32_lib.Utils.Logging as Logging
from .Alarm import AlarmData
from ..Device.Global import speaker
from ..Device.Melody import ALARM_TUNE

FILENAME = "/data/alarms.bin"
logger = Logging.Logger("AlarmMgr", Logging.Level.INFO)

class AlarmManager:
    def __init__(self):
        self.alarms: list[AlarmData] = []
        self.is_ringing = False
        self.snooze_until = 0
        self.load()

    def load(self):
        self.alarms = []
        try:
            with open(FILENAME, "rb") as f:
                while True:
                    chunk = f.read(AlarmData.SIZE)
                    if not chunk or len(chunk) < AlarmData.SIZE:
                        break
                    self.alarms.append(AlarmData.from_bytes(chunk))
            logger.info(f"Loaded {len(self.alarms)} alarms.")
        except OSError:
            logger.warning("No alarm file found, creating new.")
            self.save()

    def save(self):
        try:
            with open(FILENAME, "wb") as f:
                for alarm in self.alarms:
                    f.write(alarm.to_bytes())
            logger.info("Alarms saved.")
        except Exception as e:
            logger.error(f"Failed to save alarms: {e}")

    def add(self, alarm: AlarmData):
        self.alarms.append(alarm)
        self.save()

    def delete(self, index: int):
        if 0 <= index < len(self.alarms):
            self.alarms.pop(index)
            self.save()

    def update(self, index: int, alarm: AlarmData):
        if 0 <= index < len(self.alarms):
            self.alarms[index] = alarm
            self.save()

    def get_all_dict(self):
        return [a.to_dict() for a in self.alarms]

    def stop_ringing(self):
        self.is_ringing = False
        speaker.quiet()

    async def check_loop(self):
        """Async task to check alarms every second"""
        last_min = -1
        
        while True:
            t = Time.Time() # Get current system time
            # 0=Mon, 6=Sun in standard python/micropython Time.Time usually,
            # BUT micropython utime.localtime() returns weekday 0-6 (Mon-Sun).
            # Our AlarmData uses 0=Sun, ... 6=Sat logic (Bit 6 is Sun).
            # Need to map:
            # Sys: 0(Mon), 1(Tue), 2(Wed), 3(Thu), 4(Fri), 5(Sat), 6(Sun)
            # AlarmData Index: 0(Sun), 1(Mon)...
            
            sys_weekday = t.weekday # 0=Mon, 6=Sun
            # Convert to our AlarmData index (0=Sun, 1=Mon)
            alarm_day_idx = (sys_weekday + 1) % 7
            
            # Check only once per minute
            if t.minute != last_min:
                last_min = t.minute
                
                for idx, alarm in enumerate(self.alarms):
                    if (alarm.enable) and (alarm.days[alarm_day_idx] or alarm.isOnce()) and \
                      (alarm.hour == t.hour and alarm.minute == t.minute):
                        
                        logger.info(f"Alarm Triggered! {t.hour}:{t.minute}")
                        self.is_ringing = True
                        asyncio.create_task(self._ring_task())
                        if alarm.isOnce():
                            self.update(idx, AlarmData(alarm.hour, alarm.minute, False, False, False, False, False, False, False, False))
                        break

            await asyncio.sleep(1)

    async def _ring_task(self):
        """Plays melody while ringing"""
        while self.is_ringing:
            await speaker.async_play(ALARM_TUNE)
            await asyncio.sleep(1) 

manager = AlarmManager()