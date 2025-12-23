"""
# file: /config.py

"""
import micropython_esp32_lib.System.Time as Time
import micropython_esp32_lib.Network.WiFi as WiFi

DeviceName = "AlarmClock"
TimeZone = 8

# WiFi Configurations
WifiConfigs: list[WiFi.Config] = [
  WiFi.Config("NUU-EECS-CSIE-WMN", "B4-406-WMN"),
  WiFi.Config("CSIE406_DEV", "406406406"),
  WiFi.Config("dlink-AC58", "406406406"),
  WiFi.Config("B4-401-2 PC3", "B4-401-2 PC3"),
  WiFi.Config("ChenHR-SamsungGalaxyA33", "m1324002"),
  WiFi.Config("m1324002", "m1324002"),
  WiFi.Config("444", "obaba664"),
  WiFi.Config("Huawei Mate 60 Pro", "0961571585"),
]

# NTP Servers
NtpHosts_Cloudflare: list[str]  = ["time.cloudflare.com"]
NtpHosts_Google: list[str]      = ["time.google.com"]
NtpHosts_Microsoft: list[str]   = ["time.windows.com"]
NtpHosts_Facebook: list[str]    = ["time1.facebook.com", "time2.facebook.com", "time3.facebook.com", "time4.facebook.com", "time5.facebook.com"]
NtpHosts_Apple: list[str]       = ["time.asia.apple.com", "time.apple.com", "time.euro.apple.com"]
NtpHosts_Stdtime_ROC: list[str] = ["time.stdtime.gov.tw", "tock.stdtime.gov.tw", "watch.stdtime.gov.tw", "clock.stdtime.gov.tw", "tick.stdtime.gov.tw"]
NtpHosts: list[str] = NtpHosts_Cloudflare + NtpHosts_Google + NtpHosts_Microsoft + NtpHosts_Facebook + NtpHosts_Apple + NtpHosts_Stdtime_ROC