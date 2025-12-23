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
