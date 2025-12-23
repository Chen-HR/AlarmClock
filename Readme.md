# ESP32 Asynchronous Smart Alarm Clock

這是一個基於 **ESP32** 與 **MicroPython** 開發的智慧鬧鐘專案。
它採用全非同步 (`uasyncio`) 架構設計，具備網頁管理介面、RESTful API、NTP 自動對時以及 OLED 資訊顯示功能。

## ✨ 特色 (Features)

* **⚡ 全非同步架構**：使用 `uasyncio` 同時處理網路請求、按鈕輸入、螢幕刷新與蜂鳴器旋律，互不阻塞。
* **🌐 網頁管理介面 (Web UI)**：
  * 內建響應式網頁 (Hosted on ESP32)。
  * 可新增、編輯、刪除鬧鐘。
  * 支援「一次性」與「特定星期」重複響鈴設定。
* **⏰ 精準對時**：開機後自動連線 WiFi 並透過 NTP 伺服器校正時間。
* **💾 斷電記憶**：鬧鐘設定儲存於 `alarms.bin`，斷電重啟後資料不遺失。
* **📟 OLED 狀態顯示**：即時顯示日期、時間、IP 位址與鬧鐘狀態。
* **🎵 旋律鈴聲**：使用 PWM 驅動蜂鳴器播放多音階旋律。

## 🛠️ 硬體需求與接線 (Pinout)

本專案預設的腳位定義位於 `src/alarmclock/Device/Global.py`，請依照下表連接硬體 (適用於 ESP32-S3 或類似開發板，一般 ESP32 需自行修改 I2C 腳位)：

| Component | ESP32 Pin | Note |
| :--- | :--- | :--- |
| **OLED (SSD1306)** | | I2C Address: 0x3C |
| SCL | GPIO 7 | *需確認開發板定義* |
| SDA | GPIO 6 | *需確認開發板定義* |
| **Buttons** | | Active Low (Pull-Up) |
| Stop Alarm (Btn 0) | GPIO 19 | 按下停止鬧鐘 |
| Btn 1 | GPIO 20 | 預留功能 |
| Btn 2 | GPIO 21 | 預留功能 |
| **Output** | | |
| Speaker/Buzzer | GPIO 35 | PWM 音頻輸出 |
| Onboard LED | GPIO 48 | NeoPixel (WS2812) |
| RGB LED (Ext) | 18(R), 17(G), 16(B) | 共陰/共陽需視配置調整 |
| **Sensors** | | |
| DHT11 | GPIO 4 | 溫濕度感測 |
| PhotoResistor | GPIO 5 | 光敏電阻 (ADC) |

## 📂 專案結構

```text
/
├── DeviceBasic/           # 啟動腳本與設定
│   ├── boot.py            # 開機初始化 (RTC/Timezone)
│   ├── main.py            # 程式入口
│   └── config.py          # WiFi 與 NTP 設定檔
├── alarmclock/            # 核心應用邏輯
│   ├── Clock/             # 鬧鐘管理與資料結構
│   ├── Device/            # 硬體裝置封裝 (Display, Input, Global)
│   ├── Network/           # 網路功能 (WiFi Mgr, Web Server, API)
│   └── Static/            # 網頁前端檔案 (index.html)
└── lib/                   # 依賴函式庫
    ├── asynchttpserver/   # 非同步 HTTP 伺服器
    └── micropython_esp32_lib/ # 硬體驅動封裝庫
```

## 🚀 安裝與部署 (Installation)

1. **準備環境**：
    * 確保 ESP32 已燒錄支援 `uasyncio` 的 MicroPython 韌體 (建議 v1.20+)。
    * 安裝 Python 工具 `mpremote` 或使用 VSCode Pymakr 插件。

2. **上傳程式碼**：
    將以下資料夾上傳至 ESP32 的根目錄 `/`：
    * `src/alarmclock` -> `/lib/alarmclock` (或直接放在根目錄 `/alarmclock`)
    * `src/micropython_esp32_lib` -> `/lib/micropython_esp32_lib`
    * `src/asynchttpserver` -> `/lib/asynchttpserver`
    * `src/DeviceBasic/config.py` -> `/config.py`
    * `src/DeviceBasic/boot.py` -> `/boot.py`
    * `src/DeviceBasic/main.py` -> `/main.py`

3. **設定 WiFi**：
    修改 ESP32 內的 `/config.py` 檔案，加入您的 WiFi SSID 與密碼：

    ```python
    WifiConfigs = [
      WiFi.Config("Your_SSID", "Your_Password"),
      # ...
    ]
    ```

4. **重新啟動**：
    重置開發板，觀察 OLED 螢幕或序列埠 (Repl) 輸出。

## 📖 使用說明 (Usage)

### 1. 連線至管理介面

開發板啟動並連上 WiFi 後，OLED 螢幕將顯示 **IP 位址**。
請使用電腦或手機瀏覽器開啟：`http://<ESP32_IP_ADDRESS>`

### 2. 設定鬧鐘

* **新增**：點擊網頁下方的「+ 新增鬧鐘」，設定時間與重複星期。
* **開關**：透過列表中的滑桿快速啟用或停用鬧鐘。
* **刪除**：點擊垃圾桶圖示刪除鬧鐘。

### 3. 停止鬧鐘

當鬧鐘響起時：

* 按下 **Btn 0 (GPIO 19)** 即可停止響鈴。
* 若為「一次性」鬧鐘，停止後會自動關閉啟用狀態。

## 📡 API 文件 (REST API)

| Method | Endpoint | Description | Payload Example |
| :--- | :--- | :--- | :--- |
| **GET** | `/api/alarms` | 取得所有鬧鐘列表 | - |
| **POST** | `/api/alarms` | 新增鬧鐘 | `{"time":"07:30", "enable":true, "days":{"Mon":true...}}` |
| **PUT** | `/api/alarms` | 修改鬧鐘 | `{"index": 0, "alarm": {...}}` |
| **DELETE** | `/api/alarms` | 刪除鬧鐘 | `{"index": 0}` |

## 📦 依賴項目 (Dependencies)

本專案依賴以下自訂函式庫：

* [`micropython_esp32_lib` v0.2.2-beta.1](https://github.com/Chen-HR/MicroPython-ESP32-lib): 封裝 System, Device, Network 等底層操作。
* [`asynchttpserver` v2.1.1-beta.1](https://github.com/Chen-HR/AsyncHTTPServer): 輕量級非同步 HTTP Server。
* `ssd1306`: MicroPython 官方 OLED 驅動。

## 📝 License

MIT License
