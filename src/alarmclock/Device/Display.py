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