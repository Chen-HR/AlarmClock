"""
# file: ./alarmclock/Device/Global.py
"""
import machine # type: ignore
import ssd1306
import mfrc522_async_sync as mfrc522_async
from micropython_esp32_lib.System import Digital
from micropython_esp32_lib.Device import Button
from micropython_esp32_lib.Device import DHT
from micropython_esp32_lib.Device import LightSensor
from micropython_esp32_lib.Device import LED
from micropython_esp32_lib.Device import Speaker

# --- Display ---
# OLED SSD1306 I2C
i2c_oled = machine.I2C(0, scl=machine.Pin(7), sda=machine.Pin(6), freq=400000)
oled: ssd1306.SSD1306_I2C = ssd1306.SSD1306_I2C(128, 64, i2c_oled)

# --- Indication ---
# Onboard RGB LED (NeoPixel)
led_onBoard: LED.RGBLEDPixels = LED.RGBLEDPixels(machine.Pin(48, machine.Pin.OUT), 1)

# External RGB LED (PWM)
# Common Cathode/Anode logic handles in the library, assuming standard setup
led_rgb: LED.RGBLED = LED.RGBLED(
  LED.LED(machine.Pin(18)),
  LED.LED(machine.Pin(17)),
  LED.LED(machine.Pin(16)),
  LED.LED(machine.Pin(15)) # Alpha/Common
)

# Speaker
speaker: Speaker.Speaker = Speaker.Speaker(machine.Pin(35))

# --- Input / Sensors ---
# Buttons
# Assuming Active Low (pressed = 0) based on previous context, using Pull-up
btn_0: Button.BaseButton = Button.CountFilteringImmediateDebounceButton(
    machine.Pin(19, machine.Pin.IN, machine.Pin.PULL_UP), 
    Digital.Signal.HIGH # Released Signal
)
btn_1: Button.BaseButton = Button.CountFilteringImmediateDebounceButton(
    machine.Pin(20, machine.Pin.IN, machine.Pin.PULL_UP), 
    Digital.Signal.HIGH
)
btn_2: Button.BaseButton = Button.CountFilteringImmediateDebounceButton(
    machine.Pin(21, machine.Pin.IN, machine.Pin.PULL_UP), 
    Digital.Signal.HIGH
)

# Sensors
dht_sensor: DHT.DHT11 = DHT.DHT11(machine.Pin(4, machine.Pin.IN))
photo_resistor: LightSensor.PhotoResistor = LightSensor.PhotoResistor(machine.Pin(5))

# RFID
rfid: mfrc522_async.MFRC522 = mfrc522_async.MFRC522(
    sck=10, mosi=11, miso=12, rst=14, cs=9
)

def init():
    """Call this in boot or main to ensure everything is ready"""
    led_onBoard.set([LED.Utils.RGB(0,0,0)]) # Turn off onboard LED
    oled.fill(0)
    oled.show()
