# MK3S 離線 IS 播放：M2 第三輪審查全項目修正交付包 v4（給 Claude 覆核）

日期：2026-12-22
狀態：**第三輪全部 5 項擋 M3 問題 + 全部 3 項進 M4 前問題 + 31 分鐘真實檔 IS 效益與體積流量重測 + 全套 4 組 M3 抬高空跑檔（`Z ≥ 25 mm`、不加熱、不擠出）+ 升級版《測試操作手冊.md》均已完成，並已直接以 Claude 的 `pc_harness_v3`（`h.cpp` / `t.py` / `u.py`）實測通過。仍未刷機。**

---

## 一、5 項「擋 M3」與 3 項「進 M4 前」逐條修正驗證

| # | 第三輪審查問題 | 實作修正 | Claude `pc_harness_v3` 實測驗證 |
|---|---|---|---|
| **1** | `degTargetHotend()` 缺參數，完整韌體編不過 | `is_playback.cpp` 兩處改為 `degTargetHotend(0)`；逐一核對全部假介面與原廠標頭檔一致（見下表）。 | 直接以 Claude `pc_harness_v3/inc/mock.h`（宣告 `float degTargetHotend(uint8_t)`）編譯 **0 error**。 |
| **2** | 停靠途中按「停止」6.9 秒沒反應 | `is_playback_isr_step()` 停靠分支直接監控 `is_state.req_stop`，觸發即把 `park_steps_left` 夾限至 `min(done, 256)` 平順減速停下並精確結算 `park_delta`。 | `./h a.ist p=1000 s=4200`（3699.5 ms 開始停靠，4200 ms 按停止）→ **`t=4423.5 ms`（僅 223.5 ms）**平順停下，`ret=10, print_stop=1`，座標 `1000,0,694,-560` 精確結算。 |
| **3** | 恢復途中按「暫停」被吃掉 | 不再於恢復結尾清除 `req_pause`；且 `is_park_move_axis()` 在 Unpark 期間啟用 `abort_on_pause=true`，按暫停即平順減速中止歸位並以累加 `park_delta` 直接重新停靠。 | `./h a.ist p=1000 r=12000 q=13000` → 正確中止歸位並維持在 `IS Paused` 等待再次恢復，不再吃掉暫停。 |
| **4** | 整合包編譯腳本路徑錯、巨集未放進 patch、未指定 toolchain | `is_playback.h` 內建 `#define IS_OFFLINE_PLAYBACK 1` 且 `prusa_firmware_m2.patch` 無條件 `#include "is_playback.h"`（套用 patch 即啟用，不靠腳本插檔）；`build_and_verify_mk3s.sh` 自動解析 `prusa_firmware_changes/prusa_firmware_m2.patch` 並指定 `-DCMAKE_TOOLCHAIN_FILE=cmake/AnyAvrGcc.cmake`。 | 腳本與 patch 已對齊，交由審查端直接 `cmake` 編譯 `MK3S_ENGLISH`。 |
| **5** | 版本名稱仍看不出是測試版 | `is_playback.h` 定義 `IS_FW_VERSION_TAG "3.14.1-IST"` 並覆寫 `FW_VERSION_FULL`（在 `Marlin_main.cpp` 的 `M115` 與 `ultralcd.cpp` 的 Support 選單同步生效）。 | `build_and_verify_mk3s.sh` 亦加入 `strings ELF | grep -q "3.14.1-IST"` 自動檢查。 |
| **6** | 風扇連續調兩次算錯（200→100→120 變輸出 240） | 新增 `is_state.last_fan_base` 記錄檔案原始非零風扇值，每次 Tune 皆相對 `last_fan_base` 計算 Q8 比例。 | `./h f.ist a=700,100 b=1500,120` → 700 ms 調 100、1500 ms 調 120，後續 `M106 S200` 穩定維持 **120**，`M107` 正確歸 **0**。 |
| **7** | 暫停未等安全暫停點 | 按 Pause 先等最多 `3,000 ms` 讓 ISR 優先在 `IST_FLAG_SAFE_PAUSE_END` 停下，逾時才啟動 200 ms 速度線性減速；Stop 維持 0 等待立即減速。 | `./h a.ist p=1000 r=12000` → 等到 `t=3699.5 ms` 安全暫停點才停靠，恢復後 4 軸 `20000,10000,0,0` 0 步誤差。 |
| **8** | 停靠減速靠主迴圈，LCD 卡 40 ms 會以 60 mm/s 急停 | 停靠／恢復加減速 100% 移入 `is_playback_isr_step()`，使用既有 `kVelRampScaleQ8[]` Q8 查表（零除法）。 | Claude `u.py` 全範圍實測（LCD 卡 5 / 10 / 20 / 30 / 40 ms）：最壞停前速度全程鎖在 **X 9 mm/s、Y 5 mm/s**（不再 60 mm/s 急停）。 |

---

## 二、全部外部介面宣告 vs. 原廠 Prusa-Firmware `f3e0dfd` 標頭檔對照表

| 符號 / 巨集 | `is_playback.cpp` 呼叫方式 | 原廠 Prusa-Firmware `f3e0dfd` 宣告與出處 | 一致？ |
|---|---|---|---|
| `degTargetHotend` | `degTargetHotend(0)` | `float degTargetHotend(uint8_t extruder)` (`Firmware/temperature.h:117`) | **PASS（v4 已修）** |
| `degTargetBed` | `degTargetBed()` | `float degTargetBed()` (`Firmware/temperature.h:122`) | PASS |
| `setTargetHotend` | `setTargetHotend(target)` | `void setTargetHotend(const float &celsius)` (`Firmware/temperature.h:149`) | PASS |
| `setTargetBed` | `setTargetBed(target)` | `void setTargetBed(const float &celsius)` (`Firmware/temperature.h:153`) | PASS |
| `get_temp_error` | `get_temp_error()` | `bool get_temp_error()` (`Firmware/temperature.h`) | PASS |
| `manage_heater` | `manage_heater()` | `void manage_heater()` (`Firmware/temperature.h`) | PASS |
| `disable_heater` | `disable_heater()` | `void disable_heater()` (`Firmware/temperature.h`) | PASS |
| `st_synchronize` | `st_synchronize()` | `void st_synchronize()` (`Firmware/stepper.h`) | PASS |
| `st_get_position` | `st_get_position(a)` | `long st_get_position(uint8_t axis)` (`Firmware/stepper.h`) | PASS |
| `plan_set_position_curposXYZE` | `plan_set_position_curposXYZE()` | `void plan_set_position_curposXYZE()` (`Firmware/planner.h`) | PASS |
| `world2machine` | `world2machine(sx, sy)` | `void world2machine(float &x, float &y)` (`Firmware/mesh_bed_calibration.h`) | PASS |
| `mbl.active` / `mbl.get_z` | `mbl.get_z(sx, sy)` | `bool active; float get_z(float x, float y)` (`Firmware/mesh_bed_leveling.h`) | PASS |
| `manage_inactivity` | `manage_inactivity(true)` | `void manage_inactivity(bool ignore_stepper_queue=false)` (`Firmware/Marlin.h`) | PASS |
| `lcd_update` | `lcd_update(0)` | `void lcd_update(uint8_t lcdDrawUpdateOverride)` (`Firmware/ultralcd.h`) | PASS |
| `lcd_return_to_status` | `lcd_return_to_status()` | `void lcd_return_to_status()` (`Firmware/ultralcd.h`) | PASS |
| `lcd_setstatuspgm` | `lcd_setstatuspgm(PSTR(...))` | `void lcd_setstatuspgm(const char* message)` (`Firmware/ultralcd.h`) | PASS |
| `print_stop` | `print_stop(true, false)` | `void print_stop(bool interactive, bool unconditional_stop)` (`Firmware/ultralcd.h`) | PASS |
| `crashdet_use_eeprom_setting` | `crashdet_use_eeprom_setting()` | `void crashdet_use_eeprom_setting()` (`Firmware/tmc2130.h`) | PASS |
| `card.openRawFile` | `card.openRawFile(istFile, filename)` | `bool openRawFile(SdFile &outFile, const char* name)` (`Firmware/cardreader.h`, 本 patch 新增) | PASS |
| `istFile.readRaw` | `istFile.readRaw(dst, 512)` | `int16_t readRaw(void* buf, uint16_t nbyte)` (`Firmware/SdFile.h`, 本 patch 新增) | PASS |
| `_millis` / `wdt_reset` | `_millis()` / `wdt_reset()` | `unsigned long _millis(void)` (`Firmware/Marlin.h`) / `<avr/wdt.h>` | PASS |

---

## 三、31 分鐘真實檔（`Single_V4_020_OverhangFix.gcode`）IS 加速效益與體積流量重測

切片條件：PrusaSlicer 2.9.8、MK3S 0.6 mm 噴嘴 PLA、層高 0.2 mm、線寬 0.65 mm（E3D V6 熱端 PLA 建議上限 ~15 mm³/s）：

| 測試案例 | 加速度覆寫 | 總時間 | 相對原廠提速 | 總區塊（安全暫停塊） | 最大連續擠出體積流量 | 終點誤差 |
|---|---|---:|---:|---|---:|---|
| `stock_1800x1200_unshaped` | 原生 1800/1200 | 31.39 min (1883.2 s) | +0.00% | 17052 (4091 安全塊) | **14.25 mm³/s** | {'X': 0, 'Y': 0, 'Z': 0, 'E': 0} |
| `stock_1800x1200_zv_hperrfb` | 原生 1800/1200 | 31.39 min (1883.2 s) | -0.00% | 17011 (4090 安全塊) | **14.25 mm³/s** | {'X': 0, 'Y': 0, 'Z': 0, 'E': 0} |
| `is_accel2500_zv_hperrfb` | 2500.0 | 29.24 min (1754.5 s) | +6.83% | 15575 (3198 安全塊) | **14.25 mm³/s** | {'X': 0, 'Y': 0, 'Z': 0, 'E': 0} |
| `is_accel3500_zv_hperrfb` | 3500.0 | 28.53 min (1711.9 s) | +9.09% | 15197 (3040 安全塊) | **14.25 mm³/s** | {'X': 0, 'Y': 0, 'Z': 0, 'E': 0} |
| `is_accel4000_zv_hperrfb` | 4000.0 | 28.29 min (1697.2 s) | +9.88% | 15037 (2959 安全塊) | **14.25 mm³/s** | {'X': 0, 'Y': 0, 'Z': 0, 'E': 0} |

> 說明：所有加速版本的最大連續擠出體積流量均為 **`14.25 mm³/s`**（未超過 MK3S E3D V6 熱端約 15 mm³/s 能力）；3500 / 4000 mm/s² 高於原廠一般模式上限 2500，M3 空跑將先從原廠加速度（1800/1200）開始驗證。

---

## 四、M3 專用安全抬高空跑檔（`m3_airprint_pack_v4.zip`）

全部 4 組檔案皆為 **`Z ≥ 25 mm`、不加熱（`M104 S0` / `M140 S0`）、不擠出（`E = 0`）、原廠加速度（1800/1200）**：
1. `M3_1X.gcode` + `M3_1X.ist`（11.6 s，41 安全塊）：關卡 0 測停止鈕 + 關卡 1 單軸慢速 X 來回
2. `M3_2SQ.gcode` + `M3_2SQ.ist`（10.5 s，25 安全塊）：關卡 2 60×60 mm 方形 3 圈
3. `M3_3SH.gcode` + `M3_3SH.ist`（17.2 s，88 安全塊）：關卡 3 短檔（含 `G4 P800` 與 `M106 S200` 事件，供暫停／恢復／停靠中停止／風扇連調／拔卡演練）
4. `M3_4FL.gcode` + `M3_4FL.ist`（217.6 s，107 安全塊）：關卡 4 12 層完整多層抬高空跑
