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