"""
# file: ./alarmclock/Device/Sensors.py
"""
import uasyncio as asyncio # type: ignore
import micropython_esp32_lib.Utils.Logging as Logging
from .Global import dht_sensor, photo_resistor
from ..Network.Manager import manager as NetMgr

logger = Logging.Logger("Sensors", Logging.Level.INFO)

# 全域變數儲存最新感測數值
latest_data = {
    "temp": 0.0,
    "humi": 0.0,
    "light": 0,
    "topic": "" # Initialize empty
}

async def sensor_task(interval_s=10):
    """
    週期性讀取感測器，並透過 MQTT 發送
    """
    logger.info("Sensor task started.")
    await asyncio.sleep(5) # 等待網路連線穩定
    
    while True:
        try:
            # 1. 讀取溫濕度
            try:
                t = dht_sensor.temperature_C()
                h = dht_sensor.humidity_ratio()
                latest_data["temp"] = t
                latest_data["humi"] = h
            except Exception as e:
                logger.warning(f"DHT Read Fail: {e}")

            # 2. 讀取亮度
            try:
                l = photo_resistor.light_u16()
                latest_data["light"] = l
            except Exception as e:
                logger.warning(f"Light Read Fail: {e}")

            # 3. 確保 Topic 已設定並嘗試發送 MQTT
            try:
                mac = NetMgr.connector.getMAC_Str()
                topic = f"{mac}/"
                latest_data["topic"] = topic
                
                if NetMgr.is_mqtt_connected:
                    NetMgr.publish_mqtt(topic, latest_data)
            except Exception as e:
                logger.warning(f"MQTT Prep Fail: {e}")

        except Exception as e:
            logger.error(f"Sensor Loop Error: {e}")
        
        await asyncio.sleep(interval_s)