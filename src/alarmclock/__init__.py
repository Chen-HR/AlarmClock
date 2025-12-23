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