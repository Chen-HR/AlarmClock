"""
# file: ./alarmclock/Network/Manager.py
"""
import uasyncio as asyncio # type: ignore
import config as Config
import micropython_esp32_lib.Network.WiFi as WiFi
import micropython_esp32_lib.Network.NTP as NTP
import micropython_esp32_lib.System.Time as Time
import micropython_esp32_lib.System.Time.Sleep as Sleep
import micropython_esp32_lib.Utils.Logging as Logging

# logger = Logging.Logger("NetMgr", Logging.Level.INFO)

class NetworkManager:
    def __init__(self):
        # Single instance of AsyncConnector
        self.connector = WiFi.AsyncConnector(interface=WiFi.Mode.STA, hostname=Config.DeviceName, timeout_ms=5000, logger=Logging.Logger("WiFiConnector", Logging.Level.INFO))
        self.is_connected = False
        self.ip_address = "0.0.0.0"
        self.logger = Logging.Logger("NetMgr", Logging.Level.INFO)

    async def keep_alive_task(self, interval_ms=5000):
        """Maintains WiFi connection and Syncs NTP"""
        while True:
            # 1. Check/Connect WiFi
            if not self.connector.isConnected():
                self.is_connected = False
                self.logger.info("WiFi Disconnected. Scanning & Connecting...")
                
                if await self.connector.tryConnect(Config.WifiConfigs):
                    self.is_connected = True
                    self.ip_address = self.connector.getHostIP().__str__()
                    self.logger.info(f"WiFi Connected! IP: {self.ip_address}")
                    
                    # 2. Sync NTP immediately after connection
                    await self._sync_ntp()
                else:
                    self.logger.warning("WiFi Connection Failed. Retrying in 10s...")
                    await Sleep.async_ms(interval_ms)
            else:
                # Already connected, just sleep a bit
                await Sleep.async_ms(interval_ms)

    async def ntp_sync_task(self, interval_s=512):
        """Periodically syncs NTP if connected"""
        while True:
            if self.is_connected:
                await self._sync_ntp()
            # Sync every hour
            await Sleep.async_s(interval_s)

    async def _sync_ntp(self):
        self.logger.info("Syncing NTP...")
        try:
            # NTP.syncTimeWithNTPs is blocking in the lib, 
            # but usually fast. For strict async, we might wrap it, 
            # but here we accept the short block during network ops.
            # Using thread to avoid blocking main loop if DNS hangs? 
            # MicroPython's uasyncio doesn't easily offload to thread for return val,
            # so we just call it.
            if NTP.syncTimeWithNTPs(Config.NtpHosts):
                self.logger.info(f"NTP Sync Success. Current Time: {Time.Time()}")
            else:
                self.logger.warning("NTP Sync Failed.")
        except Exception as e:
            self.logger.error(f"NTP Error: {e}")

# Global Instance
manager = NetworkManager()