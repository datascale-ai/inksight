# 3.7 寸三色墨水屏 WFT0371CZ78（240×416）适配说明

本仓库在官方支持的面板之外，新增了对 3.7 寸三色墨水屏 **WFT0371CZ78**（240×416，黑白红，SPI）的支持，主控为 ESP32-C3。

## 构建环境

```bash
pio run -e epd_37_wft_c3_promini
```

| 宏 | 值 |
|---|---|
| `BOARD_PROFILE_*` | `BOARD_PROFILE_ESP32_C3` |
| `EPD_WIDTH` / `EPD_HEIGHT` | 416 / 240（横向逻辑画布） |
| `EPD_PANEL_*` | `EPD_PANEL_37_WFT` |
| `EPD_BPP` | 2（三色） |
| `ARDUINO_USB_MODE` / `ARDUINO_USB_CDC_ON_BOOT` | 1 / 1（原生 USB 口） |

引脚沿用 ESP32-C3 方案：SCK=GPIO4、MOSI=GPIO6、CS=GPIO7、DC=GPIO1、RST=GPIO2、BUSY=GPIO10、配置键=GPIO9、LED=GPIO3。

## 实现说明

- WFT0371CZ78 与已支持的 4.2 寸 WFT0420CZ15 同属 WFT / UC81xx 风格指令集，初始化序列（`EPD_Init_4in2b`）不显式设置 0x61 分辨率，由控制器 OTP 决定，因此换尺寸只需改数据几何。
- 面板原生为 240(W)×416(H) 竖屏，界面画布是 416×240 横屏。`epdDisplay`（1bpp）和 `epdDisplay2bpp`（三色 2bpp）在送数前把画布旋转 90°（`dx = sy, dy = EPD_WIDTH - 1 - sx`），按 30 字节/行 × 416 行写入 0x10 / 0x13 两个平面。
- 三色全刷耗时较长，`EPD_WaitUntilIdle` 在该面板下超时放宽到 35 秒。
- 相关文件：`firmware/src/epd_driver.cpp`（`EPD_PANEL_37_WFT` 分支）、`firmware/src/epd_wft.h`、`firmware/src/epd4in2_wft.h`、`firmware/platformio.ini`。

## 其他兼容性修复

- `firmware/src/network.h` 更名为 `ink_net.h`：Windows 文件系统大小写不敏感，Arduino 框架 `WiFiGeneric.h` 的 `#include "Network.h"` 会误命中项目内的 `network.h`，导致编译失败（Linux 下不受影响）。
- `firmware/src/main.cpp`：ESP-IDF 6.x（arduino-esp32 4.x）中 `esp_deep_sleep_enable_gpio_wakeup` 已更名为 `esp_sleep_enable_gpio_wakeup_on_hp_periph_powerdown`，已加 `ESP_IDF_VERSION` 版本宏分支兼容新旧 IDF。

## 已验证

- ESP32-C3（原生 USB）+ WFT0371CZ78，配网界面显示正常，横屏方向与比例正确。
- 红色通道尚未专门验证。
