"""
# file: ./alarmclock/Clock/Alarm.py
"""
import ustruct as struct # type: ignore
import ujson # type: ignore

class AlarmData:
  # Binary Format: Hour(B), Minute(B), Mode(B) -> 3 Bytes total
  STRUCT_FMT = "BBB" 
  SIZE = 3

  def __init__(self, hour: int, minute: int, enable: bool, sun: bool, mon: bool, tue: bool, wed: bool, thu: bool, fri: bool, sat: bool):
    self.hour = hour
    self.minute = minute
    self.enable = enable
    self.days = {
        0: sun, # Sunday
        1: mon, # Monday
        2: tue, # Tuesday
        3: wed, # Wednesday
        4: thu, # Thursday
        5: fri, # Friday
        6: sat  # Saturday
    }

  def isOnce(self) -> bool:
    """Check if alarm is enabled and on at least time"""
    return (self.days[0] or self.days[1] or self.days[2] or self.days[3] or self.days[4] or self.days[5] or self.days[6]) == False

  def modeCode(self) -> int:
    """Pack booleans into a single byte"""
    code = 0
    if self.enable: code |= (1 << 7)
    if self.days[0]: code |= (1 << 6) # Sun
    if self.days[1]: code |= (1 << 5) # Mon
    if self.days[2]: code |= (1 << 4) # Tue
    if self.days[3]: code |= (1 << 3) # Wed
    if self.days[4]: code |= (1 << 2) # Thu
    if self.days[5]: code |= (1 << 1) # Fri
    if self.days[6]: code |= (1 << 0) # Sat
    return code

  def to_bytes(self) -> bytes:
    """Serialize to binary"""
    return struct.pack(self.STRUCT_FMT, self.hour, self.minute, self.modeCode())

  def to_dict(self) -> dict:
    """Serialize to JSON-friendly dict for Web API"""
    return {
        "time": f"{self.hour:02d}:{self.minute:02d}",
        "enable": self.enable,
        "days": {
            "Sun": self.days[0],
            "Mon": self.days[1],
            "Tue": self.days[2],
            "Wed": self.days[3],
            "Thu": self.days[4],
            "Fri": self.days[5],
            "Sat": self.days[6]
        }
    }

  @classmethod
  def from_bytes(cls, data: bytes) -> "AlarmData":
    """Deserialize from binary"""
    try:
        h, m, code = struct.unpack(cls.STRUCT_FMT, data)
        return cls(
            hour=h,
            minute=m,
            enable=bool((code >> 7) & 1),
            sun=bool((code >> 6) & 1),
            mon=bool((code >> 5) & 1),
            tue=bool((code >> 4) & 1),
            wed=bool((code >> 3) & 1),
            thu=bool((code >> 2) & 1),
            fri=bool((code >> 1) & 1),
            sat=bool((code >> 0) & 1)
        )
    except Exception as e:
        raise ValueError(f"Corrupt alarm data: {e}")

  @classmethod
  def from_dict(cls, data: dict) -> "AlarmData":
    """Create from JSON dict"""
    try:
        time_str = data.get("time", "00:00")
        h, m = map(int, time_str.split(":"))
        days = data.get("days", {})
        return cls(
            hour=h, minute=m,
            enable=data.get("enable", False),
            sun=days.get("Sun", False),
            mon=days.get("Mon", False),
            tue=days.get("Tue", False),
            wed=days.get("Wed", False),
            thu=days.get("Thu", False),
            fri=days.get("Fri", False),
            sat=days.get("Sat", False)
        )
    except Exception:
        return cls(0, 0, False, False, False, False, False, False, False, False)