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