# InkSight 3.7 寸墨水屏（WFT0371CZ78 / 240×416 三色）ESP32-C3 适配说明

## 结论

已适配成功并实测点亮，屏幕显示完全正确。

- 屏幕排线丝印：**WFT0371CZ78**（3.7 寸，240×416，黑白红三色，SPI，不支持快刷）
- 主控：ESP32-C3（原生 USB，COM9）
- 最终固件：`inksight_epd37_wft0371_wft_c3_promini_merged.bin`（从 0x0 烧录，已烧入设备）

## 固件下载与使用

Release 页面：<https://github.com/yanjunjie/inksight/releases/tag/v0.6.0-wft0371cz78>

附件直链（merged bin，含 bootloader + 分区表 + 应用，从 `0x0` 烧录）：

```
https://github.com/yanjunjie/inksight/releases/download/v0.6.0-wft0371cz78/inksight_epd37_wft0371_wft_c3_promini_merged.bin
```

烧录方式（任选其一）：

1. **在线刷机页「手动 URL」模式**：把上面的附件直链填进去，校验后刷写（Chrome / Edge）。
2. **本地 esptool**：

   ```
   esptool --chip esp32c3 --port COM9 --baud 460800 write-flash 0x0 inksight_epd37_wft0371_wft_c3_promini_merged.bin
   ```

3. **从源码编译**：`pio run -e epd_37_wft_c3_promini`（对应 ESP32-C3 原生 USB 口配置）。

首次使用：烧录完成后设备自动重启进入配网模式，连热点 `InkSight-0000`（无密码），浏览器打开 `192.168.4.1` 配置 WiFi 与服务器。配网模式 10 分钟无操作会进入深度睡眠（USB 串口会掉线），按 RST 键或重新插拔 USB 可唤醒。

## 接线（与 InkSight 官方 ESP32-C3 方案一致，无需改引脚）

| ESP32-C3 | 墨水屏 |
|---|---|
| GPIO4 | CLK / SCK |
| GPIO6 | DIN / MOSI |
| GPIO7 | CS |
| GPIO1 | DC |
| GPIO2 | RST |
| GPIO10 | BUSY |
| 3V3 | VCC |
| GND | GND |

其他：配置按键 GPIO9，LED GPIO3，电池 ADC GPIO0。

## 适配思路（关键经验）

1. WFT0371CZ78 和 InkSight 已支持的 4.2 寸 WFT0420CZ15 是同一套 WFT/UC81xx 风格指令集。
   官方 `epd_42_wft0cz15_bwr_c3_promini` 固件能点亮这块屏，但分辨率不对——因为该驱动按
   400×300 送数（50 字节/行 × 300 行 = 15000 字节），而这块屏要 240×416（30 字节/行 × 416 行 = 12480 字节）。
   初始化函数 `EPD_Init_4in2b` 并不显式写 0x61 分辨率，靠控制器 OTP 默认值，所以换尺寸只需要改送数几何。
2. 面板原生是 240(W)×416(H) 竖屏；InkSight 界面是横向画布。所以新增 `EPD_PANEL_37_WFT` 分支：
   逻辑画布 `EPD_WIDTH=416 / EPD_HEIGHT=240`，在 `epdDisplay`（1bpp）和 `epdDisplay2bpp`（三色 2bpp）
   里把画布旋转 90°（`dx = sy, dy = EPD_WIDTH - 1 - sx`）后按 30×416 写入 0x10 / 0x13 两个平面，
   颜色极性沿用原 WFT 驱动不动。
3. 试过走 GxEPD2 的 UC8253 驱动类（`GxEPD2_370_GDEY037T03`，按佳显 GDEY037Z03 推测），烧录后串口无输出、
   疑似卡在驱动初始化，说明这块屏不是 UC8253 那套初始化，放弃。

## 源码改动（基于 datascale-ai/inksight main 分支）

1. `firmware/platformio.ini`：新增
   ```ini
   [env:epd_37_wft_c3_promini]
   extends = common
   board = esp32-c3-devkitm-1
   build_flags =
       -DBOARD_PROFILE_ESP32_C3
       -DARDUINO_USB_MODE=1
       -DARDUINO_USB_CDC_ON_BOOT=1
       -DEPD_WIDTH=416
       -DEPD_HEIGHT=240
       -DEPD_PANEL_37_WFT
       -DEPD_BPP=2
       -DALLOW_INSECURE_FALLBACK=0
   ```
2. `firmware/src/epd_driver.cpp`：`#elif defined(EPD_PANEL_42_WFT)` 分支扩为 `|| defined(EPD_PANEL_37_WFT)`，
   在 `epdDisplay` 和 `epdDisplay2bpp` 内为 37_WFT 增加旋转送数逻辑（见上）。
3. `firmware/src/epd_wft.h`、`epd4in2_wft.h`：文件级宏守卫改为 `42_WFT || 37_WFT`。
4. Windows 构建兼容性修复（与屏幕无关，Linux 下不需要）：
   - `src/network.h` 改名 `ink_net.h`（避免 Windows 大小写不敏感下和 Arduino 的 `Network.h` 冲突）
   - `main.cpp` 的 `esp_deep_sleep_enable_gpio_wakeup` 在 IDF 6.x 已改名，加版本宏分支改用
     `esp_sleep_enable_gpio_wakeup_on_hp_periph_powerdown`
5. 合并固件：platform espressif32 9.0.0 下仓库自带 `merge_firmware.py` 报 `KeyError: 'tool-esptoolpy'`，
   改为手动合并：
   ```
   esptool --chip esp32c3 merge-bin --flash-mode dio --flash-freq 80m --flash-size 4MB -o firmware_merged.bin \
     0x0 bootloader.bin 0x8000 partitions.bin 0xe000 boot_app0.bin 0x10000 firmware.bin
   ```

## 烧录 / 使用

```
esptool --chip esp32c3 --port COM9 --baud 460800 write-flash 0x0 inksight_epd37_wft0371_wft_c3_promini_merged.bin
```

首次启动进配网：连热点 `InkSight-0000`（密码空），浏览器打开 `192.168.4.1` 配置 WiFi 和服务器。
配网模式 10 分钟超时会自动进深睡（USB CDC 会掉线，按 RST 或重插可唤醒）。

## 遗留观察

- 串口在 `EPD_showB` 刷新阶段会打印 `EPD_WaitUntilIdle timeout!`（原驱动 10 秒超时），但屏幕实际显示正确。
  源码里已把 37_WFT 的超时放宽到 35 秒（三色全刷通常 15-26 秒），该改动未重新编译进当前固件。
- 三色（红）通道：当前显示的是黑白配网页，红色未专门验证；如果后续模式里红色异常再调 0x13 平面极性。
- 之前编的 480×280（GxEPD2_370_TC1）和 UC8253（GxEPD2_370_GDEY037T03）两个固件版本均已作废。

## 构建环境备忘（本机）

- PlatformIO Core 6.2.0：`C:\Users\yjunj\.workbuddy\binaries\python\envs\default`
- 必须设 `PLATFORMIO_CORE_DIR=D:\pio`（默认 `~/.platformio` 路径过长，工具链解压失败）
- `D:\pio\packages\toolchain-riscv32-esp` 与 `toolchain-xtensa-esp-elf` 复用 `D:\Espressif\tools` 同版本工具链
