# ESP32 Asynchronous Smart Alarm Clock

這是一個基於 **ESP32** 與 **MicroPython** 開發的智慧鬧鐘專案。
它採用全非同步 (`uasyncio`) 架構設計，整合了網頁管理介面、RESTful API、MQTT 即時監控、NTP 自動對時以及 OLED 資訊顯示功能。

![Snapshot](Snapshot.png)

## ✨ 特色 (Features)

* **⚡ 全非同步架構**：使用 `uasyncio` 核心，同時處理 HTTP 伺服器、MQTT 通訊、感測器讀取、按鈕輸入與蜂鳴器旋律，互不阻塞。
* **🌐 網頁管理介面 (Web UI)**：
  * 內建響應式網頁 (Hosted on ESP32)。
  * 可新增、編輯、刪除鬧鐘，支援「一次性」與「特定星期」重複響鈴。
  * **即時儀表板**：透過 WebSocket (MQTT over WebSocket) 在網頁上即時顯示溫濕度與亮度變化。
* **☁️ 物聯網整合 (MQTT)**：自動將感測器數據 (溫度、濕度、亮度) 發布至 MQTT Broker，方便遠端監控。
* **⏰ 精準對時**：開機後自動連線 WiFi 並透過 NTP 伺服器 (支援多國伺服器列表) 校正 RTC 時間。
* **💾 斷電記憶**：鬧鐘設定以二進位格式儲存於 `/data/alarms.bin`，斷電重啟後資料不遺失。
* **📟 OLED 狀態顯示**：即時顯示日期、時間、WiFi IP、連線狀態與鬧鐘啟用數量。
* **🎵 旋律鈴聲**：使用 PWM 驅動蜂鳴器播放多音階警報旋律。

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
├── src/
│   ├── DeviceBasic/           # 基礎啟動檔案
│   │   ├── boot.py            # 開機初始化 (RTC/Timezone)
│   │   ├── main.py            # 程式入口
│   │   └── config.py          # WiFi SSID, Password 與 NTP 設定
│   └── alarmclock/            # 核心應用套件
│       ├── __init__.py        # 任務排程 (Task Orchestration)
│       ├── Clock/             # 鬧鐘邏輯與檔案存取
│       ├── Device/            # 硬體驅動整合 (Global, Display, Sensors...)
│       ├── Network/           # 網路功能 (WiFi, MQTT, Server, Web)
│       └── Static/            # 前端靜態檔案 (HTML/JS/CSS)
├── lib/                       # 外部依賴庫 (需上傳至 ESP32)
│   ├── asynchttpserver/       # 非同步 HTTP Server
│   └── micropython_esp32_lib/ # 硬體與系統封裝庫
├── pyproject.toml             # Python 專案依賴定義 (uv)
└── Readme.md
```

## 🚀 安裝與部署 (Installation)

1. **準備環境**：
    1. 請確保:
       * ESP32 已燒錄支援 `uasyncio` 的 MicroPython 韌體 (實測使用v1.26.1)並
       * 本機已安裝 [uv](https://github.com/astral-sh/uv) 與 git
    2. 取得專案並進入專案目錄

       ```bash
       git clone https://github.com/Chen-HR/AlarmClock.git
       cd AlarmClock
       ```

    3. 建立並進入虛擬環境

       ```bash
       uv venv .venv
       . .venv/Scripts/activate # if on Windows, else `. .venv/bin/activate`
       ```

    4. 安裝依賴函式庫

       ```bash
       uv pip install .[dev]
       ```

    5. 確認裝置路徑

       透過 esptool 取得可見的裝置

       ```bash
       esptool read-mac
       ```

       將得到如下結果:

       ```bash
       esptool v5.1.0
       Connected to ESP32-S3 on COM13:
       Chip type:          ESP32-S3 (QFN56) (revision v0.2)
       Features:           Wi-Fi, BT 5 (LE), Dual Core + LP Core, 240MHz, Embedded PSRAM 8MB (AP_3v3)
       Crystal frequency:  40MHz
       MAC:                30:ed:a0:1f:ab:ec

       Stub flasher running.

       MAC:                30:ed:a0:1f:ab:ec

       Hard resetting via RTS pin...
       ```

       其中，`COM13`為裝置的通訊埠，後續使用`mpyespcli`進行操作

    6. 修改實際配置

       透過 `config.py` 修改實際的網路設定，例如 WiFi SSID 與密碼等。

    7. 透過 `mpyespcli` 上傳程式碼

       * 上傳核心程式碼
         使用預建置的完整包装文件（`alarmclock-0.2.0-py3-none-any.whl`）進行上傳：

         ```bash
         mpyespcli --port COM13 pkg install https://github.com/Chen-HR/AlarmClock/releases/download/v0.2.0-beta.1/alarmclock-0.2.0-py3-none-any.whl
         ```

         若失敗，則可以透過下列指令進行上傳：

         ```bash
         mpyespcli --port COM13 pkg install https://github.com/Chen-HR/AsyncHTTPServer/releases/download/v2.2.1-beta.1/asynchttpserver-2.2.1-py3-none-any.whl
         mpyespcli --port COM13 pkg install https://github.com/Chen-HR/MicroPython-ESP32-lib/releases/download/v0.2.3-beta.1/micropython_esp32_lib-0.2.3-py3-none-any.whl
         mpyespcli --port COM13 put src/alarmclock /lib/alarmclock
         ```

       * 上傳其他程式碼

         ```bash
         mpyespcli --port COM13 pkg install abc dht ssd1306
         mpyespcli --port COM13 put lib /lib
         mpyespcli --port COM13 put src/fonts /fonts
         mpyespcli --port COM13 put src/DeviceBasic/config.py /config.py
         mpyespcli --port COM13 put src/DeviceBasic/boot.py /boot.py
         # mpyespcli --port COM13 put src/DeviceBasic/main.py /main.py # To execute this command automatically at startup, please run this command.
         ```

    8. 執行程式碼

       ```bash
       mpyespcli --port COM13 test src/DeviceBasic/main.py
       ```

## 📖 使用說明 (Usage)

### 1. 網頁管理介面

當 OLED 顯示 WiFi 已連線並出現 IP 位址後，使用瀏覽器開啟 `http://<ESP32_IP>`。

* **儀表板**：網頁上方會透過 MQTT over WebSocket 自動更新感測器數值。
* **鬧鐘管理**：點擊「+」新增鬧鐘，或操作開關停用鬧鐘。

### 2. 實體操作

* **停止鬧鐘**：當鬧鐘響起時，按下 **Btn 0 (GPIO 19)** 即可停止音樂。
* **一次性鬧鐘**：若鬧鐘設定為不重複 (未選取任何星期)，響鈴停止後會自動將狀態設為關閉。

### 3. MQTT 整合

裝置預設連線至 `broker.emqx.io`，Topic 格式為 `<MAC_Address>/`。
發送內容範例 (JSON)：

```json
{
    "temp": 26.5,
    "humi": 60.2,
    "light": 3400,
    "topic": "30:ed:a0:xx:xx:xx/"
}
```

## 📡 API 文件 (REST API)

| Method | Endpoint | Description | Payload |
| :--- | :--- | :--- | :--- |
| **GET** | `/api/alarms` | 取得所有鬧鐘設定 | - |
| **POST** | `/api/alarms` | 新增鬧鐘 | `{"time":"07:30", "enable":true, "days":{"Mon":true...}}` |
| **PUT** | `/api/alarms` | 修改鬧鐘 (開關/時間) | `{"index": 0, "alarm": {...}}` |
| **DELETE** | `/api/alarms` | 刪除鬧鐘 | `{"index": 0}` |
| **GET** | `/api/sensors` | 取得最新感測器數值 | - |

## 📦 依賴函式庫 (Dependencies)

* **[micropython_esp32_lib](https://github.com/Chen-HR/MicroPython-ESP32-lib)** (v0.2.3): 提供 System, Device, Network, MQTT 等底層驅動封裝。
* **[asynchttpserver](https://github.com/Chen-HR/AsyncHTTPServer)** (v2.2.0): 輕量級非同步 HTTP 伺服器，支援路由與靜態檔案。

## 📝 License

MIT License
