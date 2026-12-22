# MK3S 離線 IS 播放：M2 審查補件報告（2026-12-22）

> **狀態與邊界聲明**：本報告回應 M2 審查之全部 5 項補件要求，並打包所有程式碼與圖表。**尚未進入 M3、未連接任何印表機、未刷機。**
> **韌體基準**：`prusa3d/Prusa-Firmware` commit `f3e0dfd481a78b222d2a82752f261adbc5a2c4d7`（v3.14.1, ATmega2560 / Einsy RAMBo 1.0a），授權維持 **GPL v3**。

---

## 摘要總覽

| 審查項 | 結論 | 關鍵驗證數據 |
|---|---|---|
| 1. 巢狀中斷 + `lcd_update` 最壞堆疊重算 | **通過** | IS 播放最壞堆疊 **886 B**（含 3 層巢狀中斷 190 B + `lcd_babystep_z` 373 B），4 塊緩衝下仍有 **1,050 B** 餘裕（距 32 B guard **1,018 B**）；原廠 `G80`/`M45` 保守上限餘裕 **284 B**（距 guard **252 B**） |
| 2. 斷電續印 / 斷料 / 撞車偵測處理 | **通過** | 三者皆已加上 `#ifdef IS_OFFLINE_PLAYBACK` 明確隔離與退出還原（`INT4` 遮罩 + 輪詢斷電切加熱、`fsensor` 與 `check_fsensor` 雙重排除、`tmc2130_sg_stop_on_crash = false` 並還原 EEPROM 設定） |
| 3. 播放中暫停 / 恢復 / 停止與測試 | **通過** | LCD 主選單在播放中鎖定為安全子集合（Live Z / Tune 僅溫度風扇 / Pause·Resume / Stop）；`simavr` 4 項狀態機測試（安全邊界與移動中減速暫停/恢復/停止）**全部 PASS** |
| 4. 5–200 mm/s 取整拍頻與高通抖動比較 | **通過** | 976 速度點完整掃描：現行法在每個 `10k ± 0.4 mm/s` 拍頻激起 RMS **11.5 µm** / 峰值 **16.8 µm**；`hp_tpdf` 壓至 **3.69 / 8.51 µm**（中位數 2.12 µm）；`hp_errfb` 在 20–199.6 mm/s 壓至 **0.96–1.61 / 2.91–3.27 µm**（中位數 1.27 µm）；全範圍 **0 反轉、0 終點誤差** |
| 5. 緩衝 3 塊 → 4 塊（366 → 488 ms） | **通過** | Slots 0–2 覆寫 `block_buffer`（1,760 B），Slot 3 配置靜態 `is_ring_slot3`（+512 B `.bss`）。`MK3S_ENGLISH` Flash 餘 **17,248 B**；40 kHz 最壞 ISR CPU **41.28%**（`< 60%`）。*註：`MK3S_lang_base` 僅餘 **30 B**（詳見 §5）* |

---

## 1. 最壞堆疊重算（含 `TIMER2_COMPB`、`TIMER5_COMPA`、`lcd_update` 與巢狀中斷）

分析工具：[`m2_bench/analyze_stack.py`](../m2_bench/analyze_stack.py)，直接解析連結後 ELF `MK3S_ENGLISH`（`avr-objdump -d -C`），逐函式計算 prologue push、`sbiw` / `subi+sbc` / `subi+sbci` / `rcall .+0` 堆疊框、ATmega2560 **3 B** 22-bit PC 回傳位址，以及間接函式指標 `(*menu_menu)()`。完整輸出見 [`output/m2/stack_analysis_v2.txt`](m2/stack_analysis_v2.txt)。

### 1.1 全系統中斷向量表與巢狀中斷模型

ATmega2560 進入任何 ISR 時硬體會清除全域 I-bit；唯有主動執行 `sei()` 的 ISR 才能被搶佔：

| 向量 | 來源 | 自身 Frame | 一般路徑 (+3B HW) | 含 Fatal 路徑 | 會開 `sei()`? | 播放中狀態 |
|---|---|---:|---:|---:|:---:|---|
| `__vector_47` | `TIMER5_COMPA` (`temp_mgr_isr`) | 16 B | **122 B** | 122 B | **是**（`temperature.cpp:1966`） | Level 1 可搶佔 |
| `__vector_14` | `TIMER2_COMPB` (`soft_pwm_isr`) | 21 B | **35 B** | 79 B（`stack_error`→`xfdump`） | **是**（`temperature.cpp:1334`） | Level 2 可搶佔 |
| `__vector_17` | `TIMER1_COMPA` (IS 播放分支) | 27 B | **33 B*** | 149 B（原廠分支） | **否**（葉中斷） | Level 3 最高優先 |
| `__vector_5` | `INT4` (Power Panic) | 34 B | 688 B | 688 B | 是 | **已在 `EIMSK` 遮罩 → 0 B** |
| `__vector_51` | `USART2_RX` | 16 B | 26 B | 26 B | 否 | 無法與 v17 同時疊加 |
| `__vector_29` | `ADC` | 16 B | 22 B | 22 B | 否 | 無法與 v17 同時疊加 |
| `__vector_25` / `36` | `USART0_RX` / `USART1_RX` | 13 B | 16 B | 16 B | 否 | 無法與 v17 同時疊加 |
| `__vector_8` / `7` | `INT7` / `INT6` (Fan tach) | 12 / 8 B | 15 / 11 B | 15 / 11 B | 否 | 無法與 v17 同時疊加 |
| `__vector_15` / `23` | `TIMER2_OVF` / `TIMER0_OVF` | 9 B | 12 B | 12 B | 否 | 無法與 v17 同時疊加 |
| `__vector_42` / `45` | `TIMER4_COMPA` / `OVF` (tone) | 8 B | 11 B | 11 B | 否 | 無法與 v17 同時疊加 |
| `__vector_12` | `WDT` | 3 B | 6 B | 61 B | 否 | 僅當機重置 |

> \* `__vector_17` IS 播放分支反組譯（[`vector17_playback_v2.asm`](m2/vector17_playback_v2.asm)）：27 B prologue push + 3 B 硬體 PC + 3 B `call __umulhisi3`（`__umulhisi3` 本身 0 push、無 `sei()`）＝ **33 B**。

- **3 層最壞巢狀中斷堆疊（播放中）** ＝ `122 B (__vector_47) + 35 B (__vector_14) + 33 B (__vector_17 IS) =` **190 B**（相較原 M2 報告 `v17+v23+v25 = 58 B` 增加 **+132 B**）。
- **註**：`__vector_47` 最深路徑：`__vector_47(16B) → temp_mgr_isr(13B) → temp_runaway_check(30B) → set_temp_error(3B) → disable_heater(1B) → temp_mgr_pid(32B)`。

### 1.2 主執行緒呼叫鏈與 `lcd_update(0)` 間接選單解析

- 主執行緒基底深度：
  - `main()`：29 B
  - `+ call process_commands()`（`call is_playback_run` 處精確深度）：3 + 161 B
  - `+ call is_playback_run()`（`openRawFile` 已設 `__attribute__((noinline))`）：3 + 127 B
  - **基底合計 = 323 B**
- `is_playback_run()` 內其他主要呼叫：
  - `openRawFile()`（啟動前，獨立呼叫，不與主迴圈重疊）：**306 B**（已移除原本耗費 563 B 的 `diveSubfolder()` → `presort()`）
  - `read_and_validate_next`（讀取 512 B + CRC）：**108 B**
  - `manage_heater()`（已隔離 `stop_and_save_print_to_ram`）：**116 B**
  - `manage_inactivity(true)`（已隔離 `get_command()` 與 `MMU2::mmu_loop()`）：**312 B**（保守包含內部殘留之 `restore_print_from_ram_and_continue` 靜態邊）
- **`lcd_update(0)` → `menu_lcd_lcdupdate_func()` (`eijmp` tail) → 播放中所有可達選單**：
  - `menu_lcd_lcdupdate_func()` 直呼統計（已隔離 SD 插拔與 `lcd_commands()`）：72 B
  - `lcd_status_screen()`：**107 B**
  - `lcd_main_menu()`（IS 專用子集合）：**112 B**
  - `lcd_tune_menu()`（僅溫度與風扇）：**101 B**
  - `lcd_sdcard_stop()`：**54 B**
  - `lcd_babystep_z()`（含 `check_babystep → delay_keep_alive → manage_inactivity` 保守上限）：**373 B**
  - `lcd_pause_print()` / `lcd_resume_print()`（IS guard 直接返回）：**3 B**（原廠 119 / 651 B）
  - `lcd_print_stop()`（IS guard 轉呼 `is_playback_request_stop()`）：**6 B**（原廠 71 B）

### 1.3 總堆疊與可用 SRAM 餘裕（4 塊緩衝）

| 情境 | 主執行緒 | 巢狀中斷 | 合計最壞堆疊 | 可用 SRAM (`SP_top - __bss_end`) | 距 `__bss_end` 餘裕 | 距 32 B Guard 餘裕 |
|---|---:|---:|---:|---:|---:|---:|
| **IS 播放中（4 塊 = 488 ms）** | 323 + 373 = **696 B** | **190 B** | **886 B** | 1,936 B | **1,050 B** | **1,018 B** |
| **IS 退出呼叫 `print_stop()`** | 323 + 74 = **397 B** | 306 B（原廠 v17） | **703 B** | 1,936 B | **1,233 B** | **1,201 B** |
| **原廠非播放最壞（`G80`/`M45` 精靈）** | **1,346 B**\* | 306 B | **1,652 B** | 1,936 B | **284 B** | **252 B** |

> \* 原廠 `process_commands()` 的靜態上界重複加總了互斥 `switch` 分支的 178 B 參數 push，實際值約 ~1,474 B（距 32 B Guard 約 ~430 B）。`STACK_GUARD_MARGIN = 32` 定義於 `Firmware/variants/MK3S.h:623`，檢查位於 `Firmware/SdFatUtil.cpp:55-59`（由 `soft_pwm_isr` 呼叫 `temperature.cpp:1319`）。

---

## 2. 斷電續印、斷料偵測、撞車偵測之播放期處理（附檔案與行號）

所有改動均包覆於 `#ifdef IS_OFFLINE_PLAYBACK`，不影響原廠未啟用該巨集之行為（完整 diff 見 [`output/m2/prusa_firmware_m2.patch`](../../prusa_firmware_changes/prusa_firmware_m2.patch)）：

| 子系統 | 原廠觸發點 | 播放時處理方式 | 檔案與行號 |
|---|---|---|---|
| **斷電續印 (`INT4_vect` / `uvlo_()`)** | `EIMSK |= (1<<4)` (`power_panic.cpp:301`)；`ISR(INT4_vect)` 呼叫 `uvlo_()`（`power_panic.cpp:322-336`）會把 `block_buffer` / planner / `sdpos` 寫入 `EEPROM_UVLO` | **雙層防護**：① 播放前在 `is_playback_run()` 內暫存並清除 `EIMSK` 的 `INT4` 位元與 `EIFR.INTF4`，退出並還原 planner 後再恢復；② 主迴圈輪詢 `EIFR & _BV(INTF4) \|\| !(PINE & _BV(4))`，一旦偵測掉電立即切斷加熱器與 X/Y/E 馬達並回傳 `IST_ERR_POWER_LOSS`（**不呼叫 `uvlo_()`、不污染 `EEPROM_UVLO`**）；③ `uvlo_()` 與 `ISR(INT4_vect)` 入口亦加防禦式 `if (is_playback_active)` 守衛，僅切馬達與加熱後進 `uvlo_drain_reset()`。 | `Firmware/is_playback.cpp` (`is_playback_run`)；`Firmware/power_panic.cpp:43-50`, `322-331`；`Firmware/is_playback.h` (`IST_ERR_POWER_LOSS`) |
| **斷料偵測 (IR Filament Sensor)** | `manage_inactivity()` 呼叫 `fsensor.update()`（`Marlin_main.cpp:8896`）；`mmu2.cpp:215` 呼叫 `check_fsensor()`（`Marlin_main.cpp:554`）；事件觸發 `triggerFilamentRemoved()` → `filRunout()` → `M600`（`Filament_sensor.cpp:127-160`） | **三層防護**：① `check_fsensor()` 加入 `&& !is_playback_active`；② `manage_inactivity()` 跳過 `fsensor.update()`；③ `Filament_sensor::triggerFilamentRemoved()` 的排除清單加入 `\|\| is_playback_active`。避免播放中誤判斷料塞入 `M600` 或 `stop_and_save_print_to_ram()` 毀損環形緩衝。 | `Firmware/Marlin_main.cpp:556-558`, `8895-8899`；`Firmware/Filament_sensor.cpp:15-17`, `140-142` |
| **撞車偵測 (TMC2130 StallGuard)** | 原廠 `stepper.cpp:958` 呼叫 `tmc2130_st_isr()`（`tmc2130.cpp:388-398`），偵測到 DIAG 腳位後設 `tmc2130_sg_crash` 並呼叫 `crashdet_stop_and_save_print()`；主迴圈 `Marlin_main.cpp:1824` 消費 `tmc2130_sg_crash` | **雙層防護**：① 播放期間 `TIMER1_COMPA_vect` 直接走 `is_playback_isr_step()`（`stepper.cpp:272-274`），完全繞過原廠 `stepper.cpp:958` 之 `tmc2130_st_isr()`；② 進入 `is_playback_run()` 前強制 `tmc2130_sg_stop_on_crash = false; tmc2130_sg_crash = 0;`，退出並還原 planner 後呼叫 `crashdet_use_eeprom_setting()`（`tmc2130.cpp:400-402`）恢復使用者 EEPROM 設定。 | `Firmware/stepper.cpp:272-274`；`Firmware/tmc2130.cpp:201`, `388-402`；`Firmware/is_playback.cpp` (`is_playback_run`) |
| **SD 插拔 / `get_command()` / `MMU2` 副作用** | `manage_inactivity()` 內之 `get_command()` (`Marlin_main.cpp:8914`) 與 `MMU2::mmu2.mmu_loop()` (`Marlin_main.cpp:8995`)；`menu_lcd_lcdupdate_func()` 之 SD 插拔處理 (`ultralcd.cpp:7433`)；`lcd_status_screen()` 之 `lcd_commands()` (`ultralcd.cpp:781`) | 播放中全部以 `!is_playback_active` 隔離，防止背景執行 `presort()` / `restore_print_from_ram_and_continue()` / `lcd_commands()` 破壞 `card` 與 `block_buffer`；若 SD 卡真的被拔除，`istFile.readRaw()` 失敗會觸發可控減速停止。 | `Firmware/Marlin_main.cpp:8913-8918`, `8992-8995`；`Firmware/ultralcd.cpp:780-785`, `7432-7435` |

---

## 3. 播放中暫停、恢復、停止：呼叫路徑與 `simavr` 測試

### 3.1 LCD 呼叫路徑

進入 `is_playback_run()` 前強制呼叫 `lcd_return_to_status()`，確保播放開始位於狀態畫面；主迴圈每輪呼叫 `manage_heater()`、`manage_inactivity(true)`、`lcd_update(0)`、`wdt_reset()`：

- **選單限制**：`lcd_main_menu()`（`ultralcd.cpp:5231-5244`）在 `is_playback_active` 下僅顯示：`Info screen`、`Live adjust Z`（條件式）、`Tune`（`ultralcd.cpp:5552-5596`，僅保留 `menuitems_temperature_common()` 溫度與風扇）、`Pause print` / `Resume print`、`Stop print`。
- **暫停路徑**：
  `lcd_update(0)` → `menu_lcd_lcdupdate_func()` → `lcd_main_menu()` → `lcd_pause_print()`（`ultralcd.cpp:1049-1057`）→ `is_playback_request_pause()` → `lcd_return_to_status()`。
  - 若遇到 `IST_FLAG_SAFE_PAUSE_END` 區塊邊界：ISR 立即設 `paused = 1`、`major_m = 0`、`steps_left = 0`、`slot_ticks = 2000`（1 kHz 零步待機，不消費後續區塊）。
  - 若在長移動中無安全邊界：主迴圈每 5 ms 將 `rate_scale_q4` 加 8，從 16（1×）線性減速至 128（1/8×）後設 `paused = 1` 鎖住目前位置，持續維持加熱監控、LCD 與 WDT。
- **恢復路徑**：
  `lcd_main_menu()` → `lcd_resume_print()`（`ultralcd.cpp:5009-5017`）→ `is_playback_request_resume()`（清 `req_pause` / `paused`）→ 主迴圈每 5 ms 將 `rate_scale_q4` 減 4 平滑加速回 16（1×）。
- **停止路徑**：
  `lcd_main_menu()` → `lcd_sdcard_stop()`（確認視窗 Yes/No，`ultralcd.cpp:5841`）→ `lcd_print_stop()` → `print_stop()`（`ultralcd.cpp:5787-5794`）→ `is_playback_request_stop()` → 若已暫停立即退出，否則在安全邊界立刻設 `done = 1` 或每 5 ms 將 `rate_scale_q4` 加 8 減速至 128 後退出；`is_playback_run()` 還原 `is_playback_active = 0`、planner、`INT4`、`crashdet` 後，再呼叫原廠 `print_stop(true, false)` 完成關檔、Z 抬升 10 mm、停靠、降溫與關閉馬達。

### 3.2 `simavr` 動態驗證結果（[`output/m2/simavr_bench_v2.txt`](m2/simavr_bench_v2.txt)）

以 `avr-g++ -mmcu=atmega2560 -DF_CPU=16000000UL -Os` 直接編譯真實 `Firmware/is_playback.cpp`，於 `simavr` @ 16 MHz 執行：

- **CRC-16-CCITT**：`"123456789"` = `0x29B1` **PASS**；真實 `sgl_v4.ist` Header `0x57E4` **PASS**；Block 0 `0x5C72` **PASS**（512 B = **23,085 cycles = 1.44 ms**）。
- **時隙總和**：`M = 0, 1, 7, 13, 20, 21, 34, 40` 之 `sum_ticks` 全數精確等於 **2,000 ticks/ms**。
- **`TEST_A`（4 塊環形繞回，串流 6 塊）**：`wr=2 rd=2 cnt=0 pos=(30,6,6,18) exp=(30,6,6,18)` **PASS**。
- **`TEST_B`（安全邊界暫停與恢復）**：`x_pause=20(exp 20) hold=OK (50 ticks, 0 step, OCR1A=2000) x_end=32(exp 32)` **PASS**。
- **`TEST_C`（移動中減速暫停與恢復）**：`OCR1A 100→800` 單調遞增、`hold=OK`、`x_end=80(exp 80)` **PASS**。
- **`TEST_D1`（安全邊界停止）**：`rd=1(exp 1) x=12(exp 12)` **PASS**。
- **`TEST_D2`（移動中減速停止）**：`OCR1A 100→800 scale=128` **PASS**。

---

## 4. 5–200 mm/s 取整拍頻分析與「高通抖動後取整」比較

修正 `simulator.py` 的 `reconstruct_mcu_step_waveform()` 零偏差中點擺放（消除高速下人為 `+v·dt_sim` 直流落後），並以向量化掃描 **5.0–200.0 mm/s（步距 0.2 mm/s，共 976 速點）** 及 **0.5–15.0 mm/s 低速防反轉驗證**（1 ms 時隙、100 steps/mm、40 Hz `ζ=0.1` 模型）。完整圖表見 [`output/quantization_5_200_dither.png`](quantization_5_200_dither.png)，數據 JSON 見 [`output/quantization_5_200_summary.json`](quantization_5_200_summary.json)。

實作位置：[`mk3s_is/pressure_advance.py`](../mk3s_is/pressure_advance.py)（`quantize_axis_to_steps()`），可由 CLI `--dither {none,hp_tpdf,hp_errfb}` 啟用（預設維持 `none` 以相容既有 M1 基準測試）：
- **`hp_tpdf`**：速度閘控高通 TPDF 抖動（`d[k] = gate[k]·(u[k] - u[k-1])`, `u ~ U(-0.5, 0.5)`，`< 4 mm/s` 歸零、`≥ 8 mm/s` 達增益 0.85），將量化雜訊推往 Nyquist（500 Hz）。
- **`hp_errfb`**：速度閘控一階高通誤差回授（`α = 0.80`）+ 小幅高通 TPDF（增益 0.35，`< 5 mm/s` 歸零、`≥ 9 mm/s` 全開）。
- **精確終點與零反轉保證**：起終點與靜止轉折點抖動強制歸零，並執行雙向單調夾限（Forward + Backward clamp），保證 **0 反轉** 且 **0 終點步數誤差**。

### 4.1 5–200 mm/s 全範圍統計比較（RMS / 峰值振動，µm）

| 模式 | 全域最大 RMS / 峰值 | 中位數 RMS / 峰值 | 10.4 mm/s | 50.4 mm/s | 100.4 mm/s | 199.6 mm/s | 總反轉數 (0.5–200) | 終點誤差 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`none`（現行累積取整）** | 11.56 / 16.82 (@180.4) | 1.61 / 2.74 | 11.44 / 16.39 | 11.48 / 16.51 | 11.51 / 16.62 | 11.30 / 16.27 | **0** | **0** |
| **`hp_tpdf`（高通 TPDF）** | **3.69 / 8.51** (@7.0/10.0) | 2.12 / 5.33 | 3.40 / 7.92 | 2.47 / 5.64 | 2.47 / 5.62 | 2.55 / 7.43 | **0** | **0** |
| **`hp_errfb`（高通誤差回授+TPDF）** | 5.79 / 8.32 (@5.2\* ) | **1.27 / 3.18** | **1.84 / 5.26** | **0.97 / 2.94** | **0.98 / 2.91** | **1.61 / 3.27** | **0** | **0** |

> \* `hp_errfb` 在 5.2 mm/s 剛跨過閘門（0.52 step/slot）處出現單一過渡尖峰 5.79 / 8.32 µm，仍遠低於現行 16.82 µm；在 20–199.6 mm/s 所有拍頻點皆穩定壓在 **RMS < 1.7 µm / 峰值 < 3.3 µm**，且在整數倍速度 `10.0 mm/s` 維持 **0.024 / 0.104 µm**。0.5–4.5 mm/s 區間兩種模式皆自動閘控關閉，與現行法完全一致。
> **位置誤差權衡**：`hp_tpdf` / `hp_errfb` 最大時隙邊界誤差由 5.0 µm 增至 12.8 / 16.0 µm（高頻 ±1 步抖動換取 40 Hz 拍頻抑制 3–10×）。

### 4.2 轉角效能與真實 G-code 驗證（含 Dither）

- **90° 轉角 40 Hz ZV 抑振率**（`tests/test_dither_quantization.py`，28/28 `pytest` 全數通過）：`hp_tpdf` 與 `hp_errfb` 皆維持 **≥ 90%**（先前檢驗 `hp_tpdf` 為 **96.77%**）。
- **真實 G-code `Single_V4_020_OverhangFix.gcode`**（僅 X/Y 啟用 dither，Z/E 維持原累積取整）：
  - `--dither hp_tpdf`（[`real_hp_tpdf_metrics.json`](real_hp_tpdf_metrics.json)）：終點誤差 `X:0, Y:0, Z:0, E:0`，擠出誤差 `0.000027%`，最大單軸 **22 kHz** / 4 軸合計 **28 kHz**，0 溢位、0 區塊不符。
  - `--dither hp_errfb`（[`real_hp_errfb_metrics.json`](real_hp_errfb_metrics.json)）：終點誤差 `X:0, Y:0, Z:0, E:0`，擠出誤差 `0.000027%`，最大單軸 **22 kHz** / 4 軸合計 **29 kHz**，0 溢位、0 區塊不符。

---

## 5. 緩衝區擴充（3 塊 → 4 塊：366 → 488 ms）與最新資源表

因 §1 堆疊重算後仍有 **1,050 B** 餘裕（距 32 B Guard **1,018 B**），已將 `IST_RING_BLOCKS` 由 3 塊擴至 **4 塊**（Slots 0–2 覆寫 `block_buffer` 1,760 B，Slot 3 為靜態 `is_ring_slot3` +512 B `.bss`；完整數據見 [`output/m2/sizes_v2.txt`](m2/sizes_v2.txt)）：

| 建置目標 | Flash（上限 253,952 B） | Flash 剩餘 | RAM（上限 8,192 B） | RAM 剩餘 | 備註 |
|---|---:|---:|---:|---:|---|
| 原廠 `MK3S_ENGLISH` | 230,956 B | 22,996 B | 5,665 B | 2,527 B | 基準線 |
| 原 M2（3 塊，補件前）`MK3S_ENGLISH` | 235,546 B | 18,406 B | 5,743 B | 2,449 B | 366 ms |
| **本次（4 塊 + 防護 + 暫停停止）`MK3S_ENGLISH`** | **236,704 B** | **17,248 B** | **6,256 B** | **1,936 B** | **488 ms，安全餘裕充足** |
| 原廠 `MK3S_lang_base` | 248,134 B | 5,818 B | 5,654 B | 2,538 B | 基準線 |
| 原 M2（3 塊，補件前）`MK3S_lang_base` | 252,746 B | 1,206 B | 5,734 B | 2,458 B | 366 ms |
| **本次（4 塊 + 防護 + 暫停停止）`MK3S_lang_base`** | **253,922 B** | **30 B** | **6,247 B** | **1,945 B** | `MK3S_MULTILANG` 全 14 語系已成功連結，但 Flash 幾近貼頂（僅餘 30 B） |

### 播放中斷 CPU%（4 塊緩衝，`simavr` 實測 body + 151 cycles/ISR 保守開銷）

| 步頻場景 | ISR 次數/ms | 一般時隙 cycles | 一般 CPU% | 最壞時隙 cycles\* | 最壞 CPU% | 門檻 |
|---|---:|---:|---:|---:|---:|---|
| 20 kHz (`M=20`, `step_loops=1`) | 20 | 2,503 + 3,020 = 5,523 | 34.52% | 5,628 | 35.18% | `< 60%` PASS |
| 34 kHz (`M=34`, `step_loops=2`) | 17 | 3,056 + 2,567 = 5,623 | 35.14% | — | — | `< 60%` PASS |
| **40 kHz (`M=40`, `step_loops=2`)** | **20** | **3,483 + 3,020 = 6,503** | **40.64%** | **6,605** | **41.28%** | **`< 60%` PASS** |

> \* 最壞時隙同時發生：換塊繞回（4-block wrap）+ 4 軸 DIR 同時反轉 + MBL Z 補償 + Live Z babystep。相較 3 塊版本僅增加約 **+0.05%** CPU。

---

## 6. 備註與 M3 前保留事項

1. **多語系 Flash 余量**：`MK3S_ENGLISH` 尚餘 **17,248 B** 非常充裕；`MK3S_lang_base` 目前僅餘 **30 B**（雖成功連結全部 14 國語言）。若日後要在多語系版中加入更多保護邏輯，需參考 `output/m2/feature_savings.txt` 停用非核心功能騰出空間（或在建置期僅保留英文/單語）。
2. **高加速度真實檔切片**：如審查指出，原真實檔 `Single_V4_020_OverhangFix.gcode` 受限於 `M201 X1800 Y1200`，尚未吃到 IS 提速紅利；待獲准進入 M4 前再另行準備高加速度版本。
3. **本階段未觸碰硬體**：所有驗證均在 PC Python 與 `simavr` 完成，尚未進行實體刷機或 M3 測試。
