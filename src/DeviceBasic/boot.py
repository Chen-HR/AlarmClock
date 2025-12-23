# This file is executed on every boot (including wake-boot from deepsleep)
#import esp
#esp.osdebug(None)
#import webrepl
#webrepl.start()

import config as Config
import micropython_esp32_lib.System.Time as Time
import micropython_esp32_lib.Utils.Logging as Logging

logger = Logging.Logger("Boot", Logging.Level.INFO)

Time.setRTC(0)
Time.setTimezone(Config.TimeZone)

logger.info(f"Boot complete.")
del logger