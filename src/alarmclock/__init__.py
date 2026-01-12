"""
# file: ./alarmclock/__init__.py
"""
import uasyncio as asyncio # type: ignore
import micropython_esp32_lib.Utils.Logging as Logging
import micropython_esp32_lib.System.Time.Sleep as Sleep
import gc

try:
    from alarmclock.Device import Global as Device
    from alarmclock.Device import Sensors as Sensors
    from alarmclock.Network import Manager as NetMgr
    from alarmclock.Clock import Manager as AlarmMgr
    from alarmclock.Network import Server as Server
    from alarmclock.Device import Display as Display
    from alarmclock.Device import Input as Input
except ImportError:
    from .Device import Global as Device
    from .Device import Sensors as Sensors
    from .Network import Manager as NetMgr
    from .Clock import Manager as AlarmMgr
    from .Network import Server as Server
    from .Device import Display as Display
    from .Device import Input as Input

async def async_gc():
    while True:
        gc.collect()
        await asyncio.sleep(60)

logger = Logging.Logger("Main", Logging.Level.INFO)

async def async_main():
    logger.info("Init...")
    Device.init()
    
    server = Server.create_server()
    await server.start()
    
    tasks = [
        asyncio.create_task(NetMgr.manager.keep_alive_task()),
        asyncio.create_task(NetMgr.manager.ntp_sync_task()),
        asyncio.create_task(AlarmMgr.manager.check_loop()),
        asyncio.create_task(Display.display_task()),
        asyncio.create_task(Input.button_task()),
        asyncio.create_task(Sensors.sensor_task(10)), # New Sensor Task
        asyncio.create_task(async_gc())
    ]
    
    logger.info("Started.")
    try:
        while True:
            await Sleep.async_ms(3600)
    except asyncio.CancelledError:
        pass
    finally:
        await server.stop()
        for t in tasks: t.cancel()

def main():
    try:
        asyncio.get_event_loop().run_until_complete(async_main())
    except:
        pass