# M2 結案報告：MK3S 韌體可行性評估（僅編譯與模擬，未刷機）

日期：2026-12-22 ｜ 基準：`prusa3d/Prusa-Firmware` `MK3` commit `f3e0dfd4` (v3.14.1) ｜ 工具鏈：`avr-gcc 7.3.0`、`binutils-avr 2.26`、`simavr 1.6`

## 1. 編譯結果：Flash 與靜態 RAM（未關閉任何原廠功能）

| 目標 | 原廠 Flash | 播放模式 Flash | 差異 | 上限（248 KiB） | 剩餘 Flash | 原廠 RAM | 播放模式 RAM | 差異 | 剩餘 SRAM（8 KiB） |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`MK3S_ENGLISH`** | 230,956 B | **235,546 B** | **+4,590 B** | 253,952 B | **18,406 B** | 5,665 B | **5,743 B** | **+78 B** | **2,449 B** |
| **`MK3S_lang_base`**（14 語系） | 248,134 B | **252,746 B** | **+4,612 B** | 253,952 B | **1,206 B** | 5,654 B | **5,734 B** | **+80 B** | **2,458 B** |

- `MK3S_MULTILANG`（含全部 14 語系 XFLASH 目錄）亦成功連結無誤。
- `avr-nm` 實測 `block_buffer = 0x06E0 = 1,760 B`（16 × 110 B），將 **3 × 512 B = 1,536 B** 環形緩衝直接覆蓋於 `block_buffer`（額外緩衝 RAM = **0 B**）。新增靜態變數僅 `is_state`（**73 B**）+ `is_playback_active`（**1 B**）+ 少量變數（共 **+78 B**）。
- 實作範圍（全以 `#ifdef IS_OFFLINE_PLAYBACK` 隔離）：新增 `Firmware/is_playback.{h,cpp}`（含 `.ist` v0.1 標頭／CRC-16-CCITT／歸零與起始位置檢查／XYZ 邊界停加熱／溫控與看門狗／欠載降速／MBL 與 Live Z 接管／TMC2130 雙緣步進 `TOGGLE`），並於 `CMakeLists.txt`、`SdFile.h`、`cardreader.{h,cpp}`、`stepper.cpp`、`temperature.cpp`、`Marlin_main.cpp` 加入最小掛鉤。已修正 Timer1 CTC 模式寫法（`OCR1A = ticks;`）並保留溢出保護。

## 2. 堆疊空間估算與量測方式（`MK3S_ENGLISH.asm` 實測，含大小寫不敏感 hex 解析）
- **量測方式**：以 `avr-size` 計算靜態剩餘 SRAM（`2,449 B`），再解析最終連結之 `MK3S_ENGLISH.asm` 每個函式實際 `push` + `SP` 扣減（ATmega2560 每次呼叫／ISR 另計 **3 B** 返回位址），並以 `build_is_su`（`-fstack-usage`）交叉確認。
- 關鍵單層 frame：`main` 25 B、`process_commands()` 161 B（與原廠相同，合計 **192 B**）、`is_playback_run` **124 B**（經拔除 176 B 標頭結構體並設 `noinline` 後）、播放迴圈 `manage_heater` 最深鏈 **464 B** / `SdBaseFile::read` **423 B** / `mbl.get_z` **343 B**。
- **最壞堆疊總計**：
  - 8.3 根目錄檔名（跳過 `chdir`/`presort`）：`794 B` + 保守疊加 ISR `58 B`（`__vector_17` 30 B + `__vector_23` 12 B + `__vector_25` 16 B）+ 間接呼叫／libgcc 保留 `128 B` = **`980 B`** → **剩餘安全餘裕 `1,469 B`**。
  - 含子目錄 `presort` 靜態最深 DFS：`961 B + 58 B + 128 B` = **`1,147 B`** → **剩餘安全餘裕 `1,302 B`**。
  - 結論：堆疊空間非常充裕（即使日後想外加第 4 塊 512 B 緩衝仍有 `790–957 B` 餘裕）。

## 3. 中斷最壞執行時間與 CPU 佔用率（`MK3S_ENGLISH.asm` 靜態 + `simavr` 16 MHz 動態實測）
- `simavr` 直接編譯同一份 `is_playback.cpp`（Timer1 CTC `/8`、Timer3 `/1` 逐週期量測）：
  - CRC-16-CCITT 驗證：`"123456789"` = `0x29B1` **PASS**；M1 真實檔 `sgl_v4.ist` 標頭 `0x57E4` / 資料塊 `0x5C72` **PASS**。主迴圈單塊 CRC 耗時 `23,590` 週期（**1.47 ms / 122 ms = 1.2%**）。
  - Timer1 槽總長驗證：`M = 0, 1, 7, 13, 20, 21, 34, 40` 全部精準等於 **`2,000` ticks（1000.0 µs，零漂移）**。
- `<__vector_17>` 固定開銷（依 `MK3S_ENGLISH.asm` 保守統計）：進入+jmp `8` + 27-reg prologue `57` + 判斷 `5` + rjmp `2` + 溢出保護 `18` + epilogue/reti `61` = **`151` 週期（9.44 µs）**。

| 情境 | `simavr` body | 含 `<__vector_17>` 開銷 | 1 ms 總週期 / 16,000 | **CPU 佔用率** | 門檻 (< 60%) |
|---|---:|---:|---:|---:|---|
| 穩態單步 (`M=20`, 4 軸) | 108 cyc | **259 cyc (16.19 µs)** | — | — | 單次 < 800 cyc |
| 最壞換塊+4 DIR+MBL+LiveZ (`M=20`) | 548 cyc | **699 cyc (43.69 µs)** | — | — | 單次 < 800 cyc |
| 穩態雙步 (`M=40`, 4 軸) | 157 cyc | **308 cyc (19.25 µs)** | — | — | 單次 < 800 cyc |
| 最壞換塊+4 DIR+MBL+LiveZ (`M=40`) | 594 cyc | **745 cyc (46.56 µs)** | — | — | 單次 < 800 cyc |
| **20 kHz**（M1 真實檔峰值，20 ISR/ms） | 2,498 cyc | — | 5,518（最壞 5,620） | **34.49%（35.12%）** | **通過** |
| **34 kHz**（E 軸 120 mm/s，17 ISR/ms） | 3,051 cyc | — | 5,618 | **35.11%** | **通過** |
| **40 kHz**（規格上限，4 軸=160k pps，20 ISR/ms） | 3,478 cyc | — | 6,498（最壞 6,597） | **40.61%（41.23%）** | **通過** |

## 4. 若需額外 Flash 餘裕之參考選項（僅量測未套用，由人決定）
| 選項（於 `MK3S_lang_base` 量測） | Flash 變化 | RAM 變化 | 備註 |
|---|---:|---:|---|
| 改用 `MK3S_ENGLISH`（只留英文） | **省 17,200 B** | +9 B | 最簡單，剩 **18,406 B** |
| 關閉 `THERMAL_MODEL_DEBUG`（D70 log） | 省 420 B | 省 17 B | 保留熱保護，僅關紀錄 |
| 關閉 `DEBUG_DCODES` / `PRUSA_FARM` | 省 0 B | 省 0 B | 目前組態下未減少連結體積 |
| 關閉 `XFLASH_DUMP` | 編譯失敗 | — | 需額外修剪相依呼叫 |

## 5. 未解決問題與建議
1. **單次最壞 ISR 的溢出保護抖動**：在 `M=20` 或 `M=40`（`OCR1A = 100` ticks = 50 µs）且剛好同時發生換塊+4 DIR 翻轉+MBL+Live Z 時，單次耗時 `699–745` 週期（`87–93` ticks），加上原廠 `TCNT1 + 16` 保護會使該單一脈衝延後 `3–9` ticks（1.5–4.5 µs，**不丟步**）。若 M3 希望完全零抖動，可將播放模式獨立成精簡 prologue ISR（省 ~80 週期）。
2. **尚未在實機驗證**：SPI SD 實際讀取延遲、真實 `M503` 參數、共振頻率與暫停/拔卡/毀損檔測試皆留待 M3。
3. **建議**：**通過 M2 全部門檻（Flash ≤ 248 KiB、堆疊餘裕 > 1.3 KB、40 kHz CPU% = 41.2% < 60%），建議評估進入 M3（空跑測試）。** 依規格第 7 節，目前停止於 M2；**M3 須機器主人明確同意並先備份 `M503` 與原廠韌體後才進行。**
