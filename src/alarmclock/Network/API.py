"""
# file: ./alarmclock/Network/API.py
"""
import ujson # type: ignore
from asynchttpserver.Message import RequestMessage, ResponseMessage
from asynchttpserver.Status import Status
from asynchttpserver import AsyncRequestHandler
from ..Clock.Alarm import AlarmData
from ..Clock.Manager import manager as AlarmMgr
from ..Device.Sensors import latest_data # Import sensor cache

class AlarmListHandler(AsyncRequestHandler):
    async def handle(self, request: RequestMessage) -> ResponseMessage:
        data = AlarmMgr.get_all_dict()
        return ResponseMessage(
            status=Status.OK,
            header={"Content-Type": "application/json"},
            body=ujson.dumps(data).encode("utf-8")
        )

class AlarmActionHandler(AsyncRequestHandler):
    async def handle(self, request: RequestMessage) -> ResponseMessage:
        try:
            body = ujson.loads(request.body)
        except ValueError:
            return ResponseMessage(Status.BAD_REQUEST, {}, b"Bad JSON")

        method = request.method.name
        try:
            if method == "POST":
                AlarmMgr.add(AlarmData.from_dict(body))
                return ResponseMessage(Status.CREATED, {}, b"Added")
            elif method == "PUT":
                idx = body.get("index")
                if idx is not None:
                    AlarmMgr.update(idx, AlarmData.from_dict(body.get("alarm", {})))
                    return ResponseMessage(Status.OK, {}, b"Updated")
            elif method == "DELETE":
                idx = body.get("index")
                if idx is not None:
                    AlarmMgr.delete(idx)
                    return ResponseMessage(Status.OK, {}, b"Deleted")
        except Exception as e:
            return ResponseMessage(Status.BAD_REQUEST, {}, str(e).encode("utf-8"))

        return ResponseMessage(Status.BAD_REQUEST, {}, b"Err")

class SensorStatusHandler(AsyncRequestHandler):
    """GET /api/sensors - Return current temperature, humidity, light"""
    async def handle(self, request: RequestMessage) -> ResponseMessage:
        # Return the cached data from Sensors.py
        return ResponseMessage(
            status=Status.OK,
            header={"Content-Type": "application/json"},
            body=ujson.dumps(latest_data).encode("utf-8")
        )