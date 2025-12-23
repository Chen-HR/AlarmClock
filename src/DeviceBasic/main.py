import micropython_esp32_lib.Utils.Logging as Logging
import micropython_esp32_lib.System.Time.Sleep as Sleep
import alarmclock

logger = Logging.Logger("Main", Logging.Level.INFO)
try: 
  logger.info("Program started.")
  alarmclock.main()
except KeyboardInterrupt:
  logger.info("Program interrupted.")
except Exception as e:
  logger.error(f"{e}")
finally:
  logger.info("Program ended")
  del logger
