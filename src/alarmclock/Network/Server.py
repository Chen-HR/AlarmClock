"""
# file: ./alarmclock/Network/Server.py
"""
import uasyncio as asyncio # type: ignore
from asynchttpserver import AsyncServer, AsyncRequestRouteHandler
from asynchttpserver.Method import Method
import micropython_esp32_lib.Utils.Logging as Logging

from .API import AlarmListHandler, AlarmActionHandler, SensorStatusHandler
from .Web import StaticFileHandler

logger = Logging.Logger("Server", Logging.Level.INFO)

def create_server() -> AsyncServer:
    router = AsyncRequestRouteHandler(Logging.Logger("Router", Logging.Level.DEBUG)) # type: ignore
    
    # Static Files
    try:
        router.static("/static", "lib/alarmclock/Static", "") # type: ignore
        router.add_route("/", StaticFileHandler("lib/alarmclock/Static/index.html", "text/html"), [Method.GET])
    except Exception as e:
        logger.error(f"Route Err: {e}")
    
    # API Routes
    router.add_route("/api/alarms", AlarmListHandler(), [Method.GET])
    action_handler = AlarmActionHandler()
    router.add_route("/api/alarms", action_handler, [Method.POST, Method.PUT, Method.DELETE])
    
    # Sensor Route
    router.add_route("/api/sensors", SensorStatusHandler(), [Method.GET])

    return AsyncServer(router, port=80, logger=Logging.Logger("Http", Logging.Level.INFO)) # type: ignore