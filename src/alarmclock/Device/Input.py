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