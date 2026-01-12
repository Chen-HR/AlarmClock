"""
# file: ./alarmclock/Network/Manager.py
"""
import uasyncio as asyncio # type: ignore
import ujson # type: ignore
import config as Config
import micropython_esp32_lib.Network.WiFi as WiFi
import micropython_esp32_lib.Network.NTP as NTP
import micropython_esp32_lib.Network.MQTT as MQTT
import micropython_esp32_lib.System.Time as Time
import micropython_esp32_lib.System.Time.Sleep as Sleep
import micropython_esp32_lib.Utils.Logging as Logging

class NetworkManager:
    def __init__(self):
        # WiFi Connector
        self.connector = WiFi.AsyncConnector(
            interface=WiFi.Mode.STA, 
            hostname=Config.DeviceName, 
            timeout_ms=5000, 
            logger=Logging.Logger("WiFi", Logging.Level.INFO)
        )
        self.is_connected = False
        self.ip_address = "0.0.0.0"
        
        # MQTT Client
        # 建立一個空的 SubscribeRouter，因為我們只發送不接收指令
        self.mqtt_router = MQTT.SubscribeRouter()
        self.mqtt_client = None
        self.is_mqtt_connected = False
        self.mqtt_broker = "broker.emqx.io"
        self.mqtt_port = 1883
        
        self.logger = Logging.Logger("NetMgr", Logging.Level.INFO)

    async def keep_alive_task(self, interval_ms=5000):
        """維護 WiFi 連線與 MQTT 連線"""
        while True:
            # 1. 檢查 WiFi
            if not self.connector.isConnected():
                self.is_connected = False
                self.is_mqtt_connected = False
                self.logger.info("WiFi Lost. Reconnecting...")
                
                if await self.connector.tryConnect(Config.WifiConfigs):
                    self.is_connected = True
                    self.ip_address = self.connector.getHostIP().__str__()
                    self.logger.info(f"WiFi OK. IP: {self.ip_address}")
                    await self._sync_ntp()
                else:
                    await Sleep.async_ms(interval_ms)
                    continue # WiFi 失敗就重試，不往下執行 MQTT
            else:
                self.is_connected = True

            # 2. 檢查 MQTT
            if self.is_connected and not self.is_mqtt_connected:
                await self._connect_mqtt()

            await Sleep.async_ms(interval_ms)

    async def _connect_mqtt(self):
        """嘗試連線 MQTT Broker"""
        try:
            client_id = f"esp32-{self.connector.getMAC_Str()}"
            self.mqtt_client = MQTT.Client(
                client_id=client_id.encode(),
                server=self.mqtt_broker,
                port=self.mqtt_port,
                user="", password="",
                keepalive=60,
                handler=self.mqtt_router
            )
            self.mqtt_client.connect()
            self.is_mqtt_connected = True
            self.logger.info(f"MQTT Connected to {self.mqtt_broker}")
        except Exception as e:
            self.logger.error(f"MQTT Connect Failed: {e}")
            self.is_mqtt_connected = False

    def publish_mqtt(self, topic: str, data: dict):
        """發送 MQTT 訊息"""
        if self.is_mqtt_connected and self.mqtt_client:
            try:
                payload = ujson.dumps(data)
                self.mqtt_client.publish(topic, payload)
                # self.logger.info(f"MQTT pub: {topic} len={len(payload)}")
            except Exception as e:
                self.logger.warning(f"MQTT Publish Error: {e}")
                self.is_mqtt_connected = False # 假設斷線，下次重連

    async def ntp_sync_task(self, interval_s=3600):
        while True:
            if self.is_connected:
                await self._sync_ntp()
            await Sleep.async_s(interval_s)

    async def _sync_ntp(self):
        try:
            if NTP.syncTimeWithNTPs(Config.NtpHosts):
                # self.logger.info("NTP Sync Done.")
                pass
        except Exception:
            pass

manager = NetworkManager()