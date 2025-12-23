# Directory: `AlarmClock`

- Export Time: 2025/12/23 12:51:43

---

## File: `AlarmClock/.gitignore`

```text
# .gitignore (https://github.com/github/gitignore/blob/main/Python.gitignore)

# Environments
venv/
.venv/
env/
.env/


lib/
tmp/

# Distribution / packaging
build/
dist/
eggs/
.eggs/
*.egg-info/
*.egg

# IDE
.vscode/

# Byte-compiled / optimized / DLL files
__pycache__/
*.py[codz]
*$py.class

# Other
*.bak
*.swp
*.log
*.tmp
*.temp
```

---

## File: `AlarmClock/.python-version`

```text
3.11

```

---

## File: `AlarmClock/pyproject.toml`

```toml
[project]
name = "alarmclock"
version = "0.1.0"
description = "Add your description here"
readme = "Readme.md"
requires-python = ">=3.11"
dependencies = [
    # "asynchttpserver==2.1.1",
    # "micropython-esp32-lib==0.2.2",
    # "micropython-esp32-stubs>=1.26.0.post1",
]
[project.optional-dependencies]
dev = [
    # "micropython-esp32-stubs",
    # "typing-extensions",
    # "pytest", 
]

[tool.uv.sources]
asynchttpserver = { url = "https://github.com/Chen-HR/AsyncHTTPServer/releases/download/v2.1.1-beta.1/asynchttpserver-2.1.1-py3-none-any.whl" }
micropython-esp32-lib = { url = "https://github.com/Chen-HR/MicroPython_ESP32_lib/releases/download/v0.2.2-beta.1/micropython_esp32_lib-0.2.2-py3-none-any.whl" }

[project.scripts]
micropython_esp32_cli = "alarmclock:main"

[build-system]
requires = ["uv_build"]
build-backend = "uv_build"

```

---

## File: `AlarmClock/Readme.md`

```markdown

```

---

## File: `AlarmClock/root.md`

```markdown

```

---

## File: `AlarmClock/uv.lock`

```text
version = 1
revision = 1
requires-python = ">=3.11"

[[package]]
name = "alarmclock"
version = "0.1.0"
source = { editable = "." }

```

---

## File: `AlarmClock/src/alarmclock/__init__.py`

```python
"""
# file: ./alarmclock/__init__.py
"""
import uasyncio as asyncio # type: ignore
import micropython_esp32_lib.Utils.Logging as Logging
import micropython_esp32_lib.System.Time.Sleep as Sleep
import gc

# Import Modules to initialize them
try:
    from alarmclock.Device import Global as Device
    from alarmclock.Network import Manager as NetMgr
    from alarmclock.Clock import Manager as AlarmMgr
    from alarmclock.Network import Server as Server
    from alarmclock.Device import Display as Display
    from alarmclock.Device import Input as Input
except ImportError:
    from .Device import Global as Device
    from .Network import Manager as NetMgr
    from .Clock import Manager as AlarmMgr
    from .Network import Server as Server
    from .Device import Display as Display
    from .Device import Input as Input

async def async_gc():
    while True:
        gc.collect()
        await asyncio.sleep(60)

# Configure Logger
logger = Logging.Logger("Main", Logging.Level.INFO)

async def async_main():
    logger.info("System initializing...")
    
    # 1. Initialize Hardware (OLED clear, etc)
    Device.init()
    
    # 2. Start Web Server
    server = Server.create_server()
    await server.start()
    
    # 3. Create Background Tasks
    tasks = [
        asyncio.create_task(NetMgr.manager.keep_alive_task()), # WiFi Auto-reconnect
        asyncio.create_task(NetMgr.manager.ntp_sync_task()),   # NTP Sync
        asyncio.create_task(AlarmMgr.manager.check_loop()),    # Alarm Checker
        asyncio.create_task(Display.display_task()),           # OLED UI
        asyncio.create_task(Input.button_task()),              # Button Handler
        asyncio.create_task(async_gc())
    ]
    
    logger.info("System started. Entering main loop.")
    
    try:
        # Keep main task alive
        while True:
            await Sleep.async_ms(3600)
    except asyncio.CancelledError:
        logger.info("Main task cancelled.")
    finally:
        logger.info("Stopping system...")
        await server.stop()
        for task in tasks:
            task.cancel()
        logger.info("System stopped.")

def main():
    try:
        # Start the asyncio loop
        asyncio.get_event_loop().run_until_complete(async_main())
    except KeyboardInterrupt:
        logger.info("Keyboard Interrupt. Exiting...")
    except Exception as e:
        logger.error(f"Critical Error: {e}")
        # Restart logic could go here
```

---

## File: `AlarmClock/src/alarmclock/Clock/Alarm.py`

```python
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
```

---

## File: `AlarmClock/src/alarmclock/Clock/Manager.py`

```python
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
```

---

## File: `AlarmClock/src/alarmclock/Device/Display.py`

```python
"""
# file: ./alarmclock/Device/Display.py
"""
import uasyncio as asyncio # type: ignore
import micropython_esp32_lib.System.Time as Time
import micropython_esp32_lib.Utils.Logging as Logging
from ..Device.Global import oled
from ..Network.Manager import manager as NetMgr
from ..Clock.Manager import manager as AlarmMgr

logger = Logging.Logger("Display", Logging.Level.INFO)

async def display_task():
    """Updates the OLED display every second"""
    logger.info("Display task started.")
    
    while True:
        try:
            # 1. Clear Screen
            oled.fill(0)
            
            # 2. Get Time
            t = Time.Time()
            # Format: HH:MM:SS
            time_str = f"{t.hour:02d}:{t.minute:02d}:{t.second:02d}"
            # Format: YYYY/MM/DD
            date_str = f"{t.year}/{t.month:02d}/{t.day:02d}"
            
            # 3. Draw Header (Date)
            oled.text(date_str, 24, 0)
            
            # 4. Draw Time (Centered, roughly)
            # Standard font is 8x8. 8 chars * 8 = 64 width. Screen is 128.
            # (128-64)/2 = 32
            # We can try to double size manually or just center standard text.
            # For visibility, we stick to standard text but positioned well.
            oled.text(time_str, 32, 20)
            
            # 5. Draw Network Status
            if NetMgr.is_connected:
                ip_short = NetMgr.ip_address
                oled.text(f"IP:{ip_short}", 0, 40)
            else:
                oled.text("WiFi: Connecting", 0, 40)
                
            # 6. Draw Alarm Status
            active_count = sum(1 for a in AlarmMgr.alarms if a.enable)
            status_str = "RINGING!" if AlarmMgr.is_ringing else f"Alarms: {active_count}"
            oled.text(status_str, 0, 56)
            
            # 7. Flush
            oled.show()
            
        except Exception as e:
            logger.error(f"Display Error: {e}")
            
        # Update every second
        await asyncio.sleep(1)
```

---

## File: `AlarmClock/src/alarmclock/Device/Global.py`

```python
"""
# file: ./alarmclock/Device/Global.py
"""
import machine # type: ignore
import ssd1306
import mfrc522_async_sync as mfrc522_async
from micropython_esp32_lib.System import Digital
from micropython_esp32_lib.Device import Button
from micropython_esp32_lib.Device import DHT
from micropython_esp32_lib.Device import LightSensor
from micropython_esp32_lib.Device import LED
from micropython_esp32_lib.Device import Speaker

# --- Display ---
# OLED SSD1306 I2C
i2c_oled = machine.I2C(0, scl=machine.Pin(7), sda=machine.Pin(6), freq=400000)
oled: ssd1306.SSD1306_I2C = ssd1306.SSD1306_I2C(128, 64, i2c_oled)

# --- Indication ---
# Onboard RGB LED (NeoPixel)
led_onBoard: LED.RGBLEDPixels = LED.RGBLEDPixels(machine.Pin(48, machine.Pin.OUT), 1)

# External RGB LED (PWM)
# Common Cathode/Anode logic handles in the library, assuming standard setup
led_rgb: LED.RGBLED = LED.RGBLED(
  LED.LED(machine.Pin(18)),
  LED.LED(machine.Pin(17)),
  LED.LED(machine.Pin(16)),
  LED.LED(machine.Pin(15)) # Alpha/Common
)

# Speaker
speaker: Speaker.Speaker = Speaker.Speaker(machine.Pin(35))

# --- Input / Sensors ---
# Buttons
# Assuming Active Low (pressed = 0) based on previous context, using Pull-up
btn_0: Button.BaseButton = Button.CountFilteringImmediateDebounceButton(
    machine.Pin(19, machine.Pin.IN, machine.Pin.PULL_UP), 
    Digital.Signal.HIGH # Released Signal
)
btn_1: Button.BaseButton = Button.CountFilteringImmediateDebounceButton(
    machine.Pin(20, machine.Pin.IN, machine.Pin.PULL_UP), 
    Digital.Signal.HIGH
)
btn_2: Button.BaseButton = Button.CountFilteringImmediateDebounceButton(
    machine.Pin(21, machine.Pin.IN, machine.Pin.PULL_UP), 
    Digital.Signal.HIGH
)

# Sensors
dht_sensor: DHT.DHT11 = DHT.DHT11(machine.Pin(4, machine.Pin.IN))
photo_resistor: LightSensor.PhotoResistor = LightSensor.PhotoResistor(machine.Pin(5))

# RFID
rfid: mfrc522_async.MFRC522 = mfrc522_async.MFRC522(
    sck=10, mosi=11, miso=12, rst=14, cs=9
)

def init():
    """Call this in boot or main to ensure everything is ready"""
    led_onBoard.set([LED.Utils.RGB(0,0,0)]) # Turn off onboard LED
    oled.fill(0)
    oled.show()

```

---

## File: `AlarmClock/src/alarmclock/Device/Input.py`

```python
"""
# file: ./alarmclock/Device/Input.py
"""
import uasyncio as asyncio # type: ignore
import micropython_esp32_lib.Utils.Logging as Logging
from ..Device.Global import btn_0, btn_1, btn_2
from ..Clock.Manager import manager as AlarmMgr

logger = Logging.Logger("Input", Logging.Level.INFO)

async def button_task():
    """Polls buttons to handle interactions"""
    logger.info("Button input task started.")
    
    while True:
        # Check Button 0 (Stop Alarm)
        # Using the async methods from the library if available, 
        # or polling isPressed if the specific implementation requires it.
        # The library's `CountFilteringImmediateDebounceButton` has `isPressed()`.
        
        if await btn_0.isPressed():
            if AlarmMgr.is_ringing:
                logger.info("Button 0 Pressed: Stopping Alarm.")
                AlarmMgr.stop_ringing()
            else:
                # Future: Maybe toggle display mode or test alarm
                pass
        
        # Debounce/Poll interval
        await asyncio.sleep(0.1)
```

---

## File: `AlarmClock/src/alarmclock/Device/Melody.py`

```python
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
```

---

## File: `AlarmClock/src/alarmclock/Network/API.py`

```python
"""
# file: ./alarmclock/Network/API.py
"""
import ujson # type: ignore
from asynchttpserver.Message import RequestMessage, ResponseMessage
from asynchttpserver.Status import Status
from asynchttpserver import AsyncRequestHandler
from ..Clock.Alarm import AlarmData
from ..Clock.Manager import manager as AlarmMgr

class AlarmListHandler(AsyncRequestHandler):
    """GET /api/alarms - List all alarms"""
    async def handle(self, request: RequestMessage) -> ResponseMessage:
        data = AlarmMgr.get_all_dict()
        return ResponseMessage(
            status=Status.OK,
            header={"Content-Type": "application/json"},
            body=ujson.dumps(data).encode("utf-8")
        )

class AlarmActionHandler(AsyncRequestHandler):
    """POST/PUT/DELETE /api/alarms - Modify alarms"""
    async def handle(self, request: RequestMessage) -> ResponseMessage:
        try:
            body = ujson.loads(request.body)
        except ValueError:
            return ResponseMessage(Status.BAD_REQUEST, {}, "Invalid JSON".encode("utf-8"))

        method = request.method.name

        if method == "POST":
            # Add new alarm
            try:
                alarm = AlarmData.from_dict(body)
                AlarmMgr.add(alarm)
                return ResponseMessage(Status.CREATED, {}, "Alarm Added".encode("utf-8"))
            except Exception as e:
                return ResponseMessage(Status.BAD_REQUEST, {}, f"Error: {e}".encode("utf-8"))

        elif method == "PUT":
            # Update alarm (requires index)
            # Expecting body: { "index": 0, "alarm": { ... } }
            idx = body.get("index")
            alarm_data = body.get("alarm")
            if idx is not None and alarm_data:
                alarm = AlarmData.from_dict(alarm_data)
                AlarmMgr.update(idx, alarm)
                return ResponseMessage(Status.OK, {}, "Alarm Updated".encode("utf-8"))
            return ResponseMessage(Status.BAD_REQUEST, {}, "Missing index or alarm data".encode("utf-8"))

        elif method == "DELETE":
            # Delete alarm
            # Expecting body: { "index": 0 }
            idx = body.get("index")
            if idx is not None:
                AlarmMgr.delete(idx)
                return ResponseMessage(Status.OK, {}, "Alarm Deleted".encode("utf-8"))
            return ResponseMessage(Status.BAD_REQUEST, {}, "Missing index".encode("utf-8"))

        return ResponseMessage(Status.METHOD_NOT_ALLOWED, {}, "Method not allowed".encode("utf-8"))
```

---

## File: `AlarmClock/src/alarmclock/Network/Manager.py`

```python
"""
# file: ./alarmclock/Network/Manager.py
"""
import uasyncio as asyncio # type: ignore
import config as Config
import micropython_esp32_lib.Network.WiFi as WiFi
import micropython_esp32_lib.Network.NTP as NTP
import micropython_esp32_lib.System.Time as Time
import micropython_esp32_lib.System.Time.Sleep as Sleep
import micropython_esp32_lib.Utils.Logging as Logging

# logger = Logging.Logger("NetMgr", Logging.Level.INFO)

class NetworkManager:
    def __init__(self):
        # Single instance of AsyncConnector
        self.connector = WiFi.AsyncConnector(interface=WiFi.Mode.STA, hostname=Config.DeviceName, timeout_ms=5000, logger=Logging.Logger("WiFiConnector", Logging.Level.INFO))
        self.is_connected = False
        self.ip_address = "0.0.0.0"
        self.logger = Logging.Logger("NetMgr", Logging.Level.INFO)

    async def keep_alive_task(self, interval_ms=5000):
        """Maintains WiFi connection and Syncs NTP"""
        while True:
            # 1. Check/Connect WiFi
            if not self.connector.isConnected():
                self.is_connected = False
                self.logger.info("WiFi Disconnected. Scanning & Connecting...")
                
                if await self.connector.tryConnect(Config.WifiConfigs):
                    self.is_connected = True
                    self.ip_address = self.connector.getHostIP().__str__()
                    self.logger.info(f"WiFi Connected! IP: {self.ip_address}")
                    
                    # 2. Sync NTP immediately after connection
                    await self._sync_ntp()
                else:
                    self.logger.warning("WiFi Connection Failed. Retrying in 10s...")
                    await Sleep.async_ms(interval_ms)
            else:
                # Already connected, just sleep a bit
                await Sleep.async_ms(interval_ms)

    async def ntp_sync_task(self, interval_s=512):
        """Periodically syncs NTP if connected"""
        while True:
            if self.is_connected:
                await self._sync_ntp()
            # Sync every hour
            await Sleep.async_s(interval_s)

    async def _sync_ntp(self):
        self.logger.info("Syncing NTP...")
        try:
            # NTP.syncTimeWithNTPs is blocking in the lib, 
            # but usually fast. For strict async, we might wrap it, 
            # but here we accept the short block during network ops.
            # Using thread to avoid blocking main loop if DNS hangs? 
            # MicroPython's uasyncio doesn't easily offload to thread for return val,
            # so we just call it.
            if NTP.syncTimeWithNTPs(Config.NtpHosts):
                self.logger.info(f"NTP Sync Success. Current Time: {Time.Time()}")
            else:
                self.logger.warning("NTP Sync Failed.")
        except Exception as e:
            self.logger.error(f"NTP Error: {e}")

# Global Instance
manager = NetworkManager()
```

---

## File: `AlarmClock/src/alarmclock/Network/Server.py`

```python
"""
# file: ./alarmclock/Network/Server.py
"""
import uasyncio as asyncio # type: ignore
from asynchttpserver import AsyncServer, AsyncRequestRouteHandler
from asynchttpserver.Method import Method
import micropython_esp32_lib.Utils.Logging as Logging

from .API import AlarmListHandler, AlarmActionHandler
from .Web import StaticFileHandler

logger = Logging.Logger("Server", Logging.Level.INFO)

def create_server() -> AsyncServer:
    # Router
    router = AsyncRequestRouteHandler(Logging.Logger("HttpRouter", Logging.Level.DEBUG)) # type: ignore
    
    # Web Routes
    try:
        router.add_route("/", StaticFileHandler("lib/alarmclock/Static/index.html", "text/html", "utf-8"), [Method.GET])
    except:
        logger.error("Failed to add web routes.")
    
    # API Routes
    api_list = AlarmListHandler()
    api_action = AlarmActionHandler()

    try:
        router.add_route("/api/alarms", api_list, [Method.GET])
        router.add_route("/api/alarms", api_action, [Method.POST])
        router.add_route("/api/alarms", api_action, [Method.PUT])
        router.add_route("/api/alarms", api_action, [Method.DELETE])
    except:
        logger.error("Failed to add api routes.")

    # Server
    server = AsyncServer(router, port=80, logger=Logging.Logger("HttpServer", Logging.Level.INFO)) # type: ignore
    return server

```

---

## File: `AlarmClock/src/alarmclock/Network/Web.py`

```python
"""
# file: ./alarmclock/Network/Web.py
"""
import uos # type: ignore
from asynchttpserver.Message import RequestMessage, ResponseMessage
from asynchttpserver.Status import Status
from asynchttpserver import AsyncRequestHandler
import micropython_esp32_lib.Utils.Logging as Logging

logger = Logging.Logger("WebHandler", Logging.Level.INFO)

class StaticFileHandler(AsyncRequestHandler):
    def __init__(self, staticFile_path: str, contentType: str = "text/plain", encoding: str = "utf-8") -> None:
        super().__init__()
        self.staticFile_path = staticFile_path
        self.contentType = contentType
        self.encoding = encoding

    """Serves the Index HTML from file"""
    async def handle(self, request: RequestMessage) -> ResponseMessage:
        try:
            # Check if file exists
            try:
                uos.stat(self.staticFile_path)
                logger.info(f"Static file found: {self.staticFile_path}")
            except OSError:
                logger.warning(f"Static file not found: {self.staticFile_path}")
                return ResponseMessage(Status.NOT_FOUND, {}, "Static file not found".encode(self.encoding))

            # Read file content
            with open(self.staticFile_path, "r") as f:
                logger.info(f"Serving static file: {self.staticFile_path}")
                content = f.read().encode(self.encoding)
            return ResponseMessage(
                status=Status.OK,
                header={"Content-Type": self.contentType, "Connection": "close"},
                body=content
            )
        except Exception as e:
            logger.error(f"Error serving web page: {e}")
            return ResponseMessage(Status.INTERNAL_SERVER_ERROR, {}, "Internal Error".encode(self.encoding))
        finally:
            import gc
            gc.collect()
```

---

## File: `AlarmClock/src/alarmclock/Static/index.html`

```html
<!DOCTYPE html>
<html lang="zh-TW">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ESP32 智慧鬧鐘</title>
    <style>
        body { font-family: sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; background: #222; color: #fff; }
        h1 { text-align: center; }
        .clock { font-size: 3em; text-align: center; margin: 20px 0; font-family: monospace; }
        .card { background: #333; padding: 15px; border-radius: 8px; margin-bottom: 10px; display: flex; justify-content: space-between; align-items: center; }
        .card div { display: flex; flex-direction: column; }
        .time-disp { font-size: 1.5em; font-weight: bold; }
        .days-disp { font-size: 0.8em; color: #aaa; }
        button { border: none; padding: 8px 12px; border-radius: 4px; cursor: pointer; margin-left: 5px; }
        .btn-del { background: #d9534f; color: white; }
        .btn-edit { background: #f0ad4e; color: white; }
        .btn-add { background: #5cb85c; color: white; width: 100%; font-size: 1.2em; padding: 10px; margin-top: 10px; }
        .switch { position: relative; display: inline-block; width: 40px; height: 24px; margin-right: 10px; }
        .switch input { opacity: 0; width: 0; height: 0; }
        .slider { position: absolute; cursor: pointer; top: 0; left: 0; right: 0; bottom: 0; background-color: #ccc; transition: .4s; border-radius: 24px; }
        .slider:before { position: absolute; content: ""; height: 16px; width: 16px; left: 4px; bottom: 4px; background-color: white; transition: .4s; border-radius: 50%; }
        input:checked + .slider { background-color: #2196F3; }
        input:checked + .slider:before { transform: translateX(16px); }
        
        /* Modal */
        .modal { display: none; position: fixed; z-index: 1; left: 0; top: 0; width: 100%; height: 100%; background-color: rgba(0,0,0,0.8); }
        .modal-content { background-color: #444; margin: 15% auto; padding: 20px; border: 1px solid #888; width: 80%; border-radius: 8px; }
        .form-group { margin-bottom: 15px; }
        label { display: block; margin-bottom: 5px; }
        input[type="time"] { width: 100%; padding: 8px; font-size: 1.2em; }
        .day-selector { display: flex; justify-content: space-between; }
        .day-selector label { display: inline-block; background: #555; padding: 5px; border-radius: 4px; cursor: pointer; }
        .day-selector input { display: none; }
        .day-selector input:checked + span { color: #5cb85c; font-weight: bold; }
    </style>
</head>
<body>
    <h1>⏰ ESP32 智慧鬧鐘</h1>
    <div class="clock" id="current-time">--:--:--</div>
    
    <div id="alarm-list"></div>
    <button class="btn-add" onclick="openModal()">+ 新增鬧鐘</button>

    <!-- Edit/Add Modal -->
    <div id="modal" class="modal">
        <div class="modal-content">
            <h2 id="modal-title">設定鬧鐘</h2>
            <input type="hidden" id="edit-index">
            <div class="form-group">
                <label>時間</label>
                <input type="time" id="input-time" required>
            </div>
            <div class="form-group">
                <label>重複</label>
                <div class="day-selector">
                    <label><input type="checkbox" id="d0"><span>日</span></label>
                    <label><input type="checkbox" id="d1"><span>一</span></label>
                    <label><input type="checkbox" id="d2"><span>二</span></label>
                    <label><input type="checkbox" id="d3"><span>三</span></label>
                    <label><input type="checkbox" id="d4"><span>四</span></label>
                    <label><input type="checkbox" id="d5"><span>五</span></label>
                    <label><input type="checkbox" id="d6"><span>六</span></label>
                </div>
            </div>
            <div style="text-align: right;">
                <button onclick="closeModal()" style="background:#777; color:fff">取消</button>
                <button onclick="saveAlarm()" class="btn-add" style="width: auto;">儲存</button>
            </div>
        </div>
    </div>

    <script>
        // Update clock locally
        setInterval(() => {
            const now = new Date();
            document.getElementById('current-time').innerText = now.toLocaleTimeString('zh-TW', {hour12: false});
        }, 1000);

        let alarms = [];

        async function fetchAlarms() {
            try {
                const res = await fetch('/api/alarms');
                alarms = await res.json();
                render();
            } catch(e) { console.error(e); }
        }

        function render() {
            const list = document.getElementById('alarm-list');
            list.innerHTML = '';
            alarms.forEach((a, idx) => {
                const daysStr = Object.entries(a.days).filter(d=>d[1]).map(d=>d[0]).join(' ');
                list.innerHTML += `
                    <div class="card">
                        <label class="switch">
                            <input type="checkbox" ${a.enable ? 'checked' : ''} onchange="toggleEnable(${idx}, this.checked)">
                            <span class="slider"></span>
                        </label>
                        <div style="flex-grow:1; margin-left:10px;">
                            <span class="time-disp">${a.time}</span>
                            <span class="days-disp">${daysStr || '一次性'}</span>
                        </div>
                        <div>
                            <!--button class="btn-edit" onclick="editAlarm(${idx})">✏️</button-->
                            <button class="btn-del" onclick="delAlarm(${idx})">🗑️</button>
                        </div>
                    </div>
                `;
            });
        }

        async function toggleEnable(idx, enable) {
            alarms[idx].enable = enable;
            await fetch('/api/alarms', {
                method: 'PUT',
                body: JSON.stringify({ index: idx, alarm: alarms[idx] })
            });
        }

        async function delAlarm(idx) {
            if(!confirm('確定刪除?')) return;
            await fetch('/api/alarms', {
                method: 'DELETE',
                body: JSON.stringify({ index: idx })
            });
            fetchAlarms();
        }

        // Modal Logic
        function openModal(idx = null) {
            document.getElementById('modal').style.display = 'block';
            if (idx !== null) {
                document.getElementById('modal-title').innerText = '編輯鬧鐘';
                document.getElementById('edit-index').value = idx;
                document.getElementById('input-time').value = alarms[idx].time;
                ['d0','d1','d2','d3','d4','d5','d6'].forEach((id, i) => {
                    const keys = ['Sun','Mon','Tue','Wed','Thu','Fri','Sat'];
                    document.getElementById(id).checked = alarms[idx].days[keys[i]];
                });
            } else {
                document.getElementById('modal-title').innerText = '新增鬧鐘';
                document.getElementById('edit-index').value = '';
                document.getElementById('input-time').value = '07:00';
                document.querySelectorAll('.day-selector input').forEach(i => i.checked = false);
            }
        }

        function closeModal() {
            document.getElementById('modal').style.display = 'none';
        }

        async function saveAlarm() {
            const time = document.getElementById('input-time').value;
            const days = {
                Sun: document.getElementById('d0').checked,
                Mon: document.getElementById('d1').checked,
                Tue: document.getElementById('d2').checked,
                Wed: document.getElementById('d3').checked,
                Thu: document.getElementById('d4').checked,
                Fri: document.getElementById('d5').checked,
                Sat: document.getElementById('d6').checked
            };
            const idx = document.getElementById('edit-index').value;
            const payload = { time, enable: true, days };

            if (idx === '') {
                await fetch('/api/alarms', { method: 'POST', body: JSON.stringify(payload) });
            } else {
                await fetch('/api/alarms', { method: 'PUT', body: JSON.stringify({ index: parseInt(idx), alarm: payload }) });
            }
            closeModal();
            fetchAlarms();
        }

        // Init
        fetchAlarms();
    </script>
</body>
</html>
```

---

## File: `AlarmClock/src/DeviceBasic/boot.py`

```python
# This file is executed on every boot (including wake-boot from deepsleep)
#import esp
#esp.osdebug(None)
#import webrepl
#webrepl.start()

import config as Config
import micropython_esp32_lib.System.Time as Time
import micropython_esp32_lib.Utils.Logging as Logging

logger = Logging.Logger("Boot", Logging.Level.INFO)

Time.setRTC(0)
Time.setTimezone(Config.TimeZone)

logger.info(f"Boot complete.")
del logger
```

---

## File: `AlarmClock/src/DeviceBasic/config.py`

```python
"""
# file: /config.py

"""
import micropython_esp32_lib.System.Time as Time
import micropython_esp32_lib.Network.WiFi as WiFi

DeviceName = "AlarmClock"
TimeZone = 8

# WiFi Configurations
WifiConfigs: list[WiFi.Config] = [
  WiFi.Config("NUU-EECS-CSIE-WMN", "B4-406-WMN"),
  WiFi.Config("CSIE406_DEV", "406406406"),
  WiFi.Config("dlink-AC58", "406406406"),
  WiFi.Config("B4-401-2 PC3", "B4-401-2 PC3"),
  WiFi.Config("ChenHR-SamsungGalaxyA33", "m1324002"),
  WiFi.Config("m1324002", "m1324002"),
  WiFi.Config("444", "obaba664"),
  WiFi.Config("Huawei Mate 60 Pro", "0961571585"),
]

# NTP Servers
NtpHosts_Cloudflare: list[str]  = ["time.cloudflare.com"]
NtpHosts_Google: list[str]      = ["time.google.com"]
NtpHosts_Microsoft: list[str]   = ["time.windows.com"]
NtpHosts_Facebook: list[str]    = ["time1.facebook.com", "time2.facebook.com", "time3.facebook.com", "time4.facebook.com", "time5.facebook.com"]
NtpHosts_Apple: list[str]       = ["time.asia.apple.com", "time.apple.com", "time.euro.apple.com"]
NtpHosts_Stdtime_ROC: list[str] = ["time.stdtime.gov.tw", "tock.stdtime.gov.tw", "watch.stdtime.gov.tw", "clock.stdtime.gov.tw", "tick.stdtime.gov.tw"]
NtpHosts: list[str] = NtpHosts_Cloudflare + NtpHosts_Google + NtpHosts_Microsoft + NtpHosts_Facebook + NtpHosts_Apple + NtpHosts_Stdtime_ROC
```

---

## File: `AlarmClock/src/DeviceBasic/main.py`

```python
import micropython_esp32_lib.Utils.Logging as Logging
import micropython_esp32_lib.System.Time.Sleep as Sleep
import alarmclock

logger = Logging.Logger("Main", Logging.Level.INFO)
try: 
  logger.info("Program started.")
  alarmclock.main()
except KeyboardInterrupt:
  logger.info("Program interrupted.")
except Exception as e:
  logger.error(f"{e}")
finally:
  logger.info("Program ended")
  del logger

```

---
