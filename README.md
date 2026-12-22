# MK3S Offline Input Shaping Playback

在原廠 8-bit **Original Prusa i3 MK3S**（ATmega2560 / Einsy RAMBo 1.0a）**不換主板**的前提下，
把 Input Shaping 與 Pressure Advance 的運算搬到電腦端預先算好，輸出 512 B SD 磁區對齊的
`.ist` v0.1 步進時間表，再由改裝版 MK3S 韌體（`3.14.1-IST`）以 `M980` 指令離線播放。

> ## ⚠️ 安全聲明：目前為 M2 v4 模擬階段，尚未刷機實測
>
> 本專案至今**只完成電腦端轉譯、振動模擬、PC 閉迴路測試與韌體編譯期分析，尚未刷入任何
> 實機、未做 M3 空跑、更未實印**。韌體待審查端以 `avr-gcc 7.3.0` 最終編譯
> `MK3S_ENGLISH` 放行後，才可依 [`docs/測試操作手冊.md`](docs/測試操作手冊.md) 進行
> M3「無耗材、不加熱、Z ≥ 25 mm 抬高空跑」5 關演練；5 關全過前**嚴禁裝載耗材或加熱實印**。
> 播放期間斷電續印、斷料偵測與撞車偵測會暫時關閉（結束後自動恢復），測試全程人員必須在旁看守，
> 並備妥原廠 3.14.1 `.hex` 以便隨時刷回。

## 專案定位與架構

```text
PrusaSlicer G-code
      │
      ▼  電腦端（Python，mk3s_offline_is/）
  解析 → 全檔 look-ahead 規劃 → Input Shaping (ZV/MZV/EI)
      → Hann 平滑 Pressure Advance → 1 ms 時隙取樣（hp_errfb 量化抖動）
      │
      ├──►  <name>.ist          512 B 對齊步進時間表（格式見 FORMAT_v0.1.md）
      └──►  <name>_is.gcode     包裝檔：歸零、網格調平後以 M980 呼叫 .ist
      │
      ▼  SD 卡 → MK3S 改裝韌體 3.14.1-IST（prusa_firmware_changes/）
  M980 離線播放：4 塊環形緩衝、40 kHz ISR 步進輸出、
  world2machine + MBL + Live Z 即時補償、暫停/停靠/恢復/停止
```

- **韌體基準**：`prusa3d/Prusa-Firmware` commit
  `f3e0dfd481a78b222d2a82752f261adbc5a2c4d7`（v3.14.1）。改動以 patch +
  `Firmware/is_playback.{h,cpp}` 形式提供，`IS_OFFLINE_PLAYBACK` 由標頭檔內建啟用，
  版本字串覆寫為 `3.14.1-IST`，不需另外注入編譯巨集。
- **`.ist` v0.1 格式**：little-endian、512 B 磁區對齊、24 B 塊標頭、每塊 122 筆
  1 ms 紀錄、CRC-16-CCITT 驗證、事件紀錄（溫度/風扇/暫停點等）。
  完整規格見 [`mk3s_offline_is/FORMAT_v0.1.md`](mk3s_offline_is/FORMAT_v0.1.md)。

## 目前進度（2026-12-22，v4）

| 里程碑 | 內容 | 狀態 |
|---|---|---|
| **M1** | Python 轉譯器、`.ist` v0.1 格式、二階振動模擬器 | ✅ 完成。`pytest` **30 passed / 1 skipped / 0 failed**（skip 為真實檔端到端測試，原始 G-code 未隨附）。報告：[`mk3s_offline_is/output/M1_REPORT.md`](mk3s_offline_is/output/M1_REPORT.md) |
| **M2** | ATmega2560 韌體播放引擎，含三輪審查修正 v4（停靠中停止、恢復中暫停、風扇相對基準比例、安全暫停點、ISR 驅動停靠/恢復等） | ✅ 模擬與 PC 閉迴路測試完成（含 40 ms LCD 卡頓壓力測試，停靠中按停止約 220 ms 平順停下）。待 `avr-gcc 7.3.0` 最終編譯放行。**尚未刷機。** 修正對照：[`docs/README_M2_V4_FOR_CLAUDE.md`](docs/README_M2_V4_FOR_CLAUDE.md) |
| **M3** | 無耗材、不加熱、Z ≥ 25 mm 抬高空跑 5 關演練 | 🟡 已備妥 4 組由簡到難空跑檔（[`samples/m3_airprint/`](samples/m3_airprint/)）與操作手冊，待 M2 放行後執行 |
| **M4** | 實印驗證 | ⬜ 未開始 |

### 安全與控制機制（M2 v4）

- 4 塊環形緩衝（488 ms：3 塊覆寫原廠 `block_buffer` + 1 靜態槽）。
- 200 ms 速度線性加減速；停靠/恢復加減速 100% 由 ISR 驅動，不受 40 ms LCD 卡頓影響。
- 停靠中按停止約 220 ms 平順停下；恢復中保留暫停請求（不吃掉）。
- 暫停優先等待安全暫停點（最多 3 秒），逾時才啟動減速停靠；停止為立即減速。
- `world2machine` + MBL（網格調平）+ Live Z 即時補償；風扇以檔案基準值比例調整、
  溫度以差值調整，避免 Tune 後被檔案事件覆寫或連續調節複利誤差。

## 實測數據

### 真實檔效益（31 分鐘檔，0.6 mm PLA）

來源：`Single_V4_020_OverhangFix.gcode`（PrusaSlicer 2.9.8、MK3S 0.6 mm 噴嘴、
層高 0.2 mm、線寬 0.65 mm），ZV 整形 + `hp_errfb` 量化。
原始數據：[`docs/real_31min_sweep_summary.json`](docs/real_31min_sweep_summary.json)。

| 設定 | 總時間 | 相對原廠提速 | 最大連續擠出體積流量 | 4 軸終點誤差 |
|---|---:|---:|---:|---:|
| 原生 1800/1200 mm/s²（未整形） | 31.39 min | — | 14.25 mm³/s | 0 |
| IS + 2500 mm/s² | 29.24 min | +6.83% | 14.25 mm³/s | 0 |
| IS + 3500 mm/s² | 28.53 min | +9.09% | 14.25 mm³/s | 0 |
| IS + 4000 mm/s² | 28.29 min | +9.88% | 14.25 mm³/s | 0 |

最大連續體積流量 14.25 mm³/s 未超過 E3D V6 熱端約 15 mm³/s 上限。
注意 3500 / 4000 mm/s² 高於原廠一般模式上限，M3 空跑將先從原廠加速度驗證。

### 資源佔用（`MK3S_ENGLISH`）

下表為 repo 內 M2 addendum 報告的實測值
（[`mk3s_offline_is/output/M2_ADDENDUM_REPORT.md`](mk3s_offline_is/output/M2_ADDENDUM_REPORT.md)、
[`mk3s_offline_is/output/m2/sizes_v2.txt`](mk3s_offline_is/output/m2/sizes_v2.txt)、
[`mk3s_offline_is/output/m2/stack_analysis_v2.txt`](mk3s_offline_is/output/m2/stack_analysis_v2.txt)）：

| 項目 | 實測值 |
|---|---|
| Flash | 236,704 / 253,952 B，剩餘 17,248 B |
| 靜態 SRAM | 6,256 / 8,192 B，剩餘 1,936 B |
| 最壞巢狀中斷堆疊 | 合計 886 B，距 `__bss_end` 餘裕 1,050 B（距 32 B guard 1,018 B） |
| 40 kHz 中斷 CPU 佔用 | 最壞約 41.28%（門檻 < 60%） |

> 註：v4 交接規格另記載一組較新的數字（Flash 剩餘約 11.4 KB、靜態剩餘 SRAM 約
> 1,845 B、最壞堆疊餘裕約 610 B、40 kHz 中斷約 43% CPU），應為 v4 修正後程式碼的
> 編譯結果，但其原始量測檔未隨 v4 交付包附上；待審查端以 `avr-gcc 7.3.0` 最終編譯
> `MK3S_ENGLISH` 後，以該次 `avr-size` / 堆疊分析輸出為準並回填本表。

## 快速重現

### 1. Python 轉譯器與測試

需求：Python 3.12（開發環境）、`numpy`、`matplotlib`；跑測試另需 `pytest`。

```bash
cd mk3s_offline_is
python3 -m venv .venv
.venv/bin/pip install numpy matplotlib pytest
.venv/bin/python -m pytest -q        # 預期：30 passed, 1 skipped

# G-code → .ist + 包裝檔（--accel-xy 同時覆寫 M201 與 M204 上限）
.venv/bin/python -m mk3s_is.cli translate <input.gcode> out.ist \
    --output-wrapper out_is.gcode --accel-xy 3500 --report-json out.json

# 轉角振動與低速量化模擬套件
.venv/bin/python -m mk3s_is.cli simulate --out-dir output
```

主要選項：`--shaper-x/--shaper-y`（`zv` 預設，可選 `mzv`/`ei`）、
`--freq-x/--freq-y`（預設 40 Hz）、`--zeta-x/--zeta-y`（預設 0.1）、
`--pa-k`、`--pa-smooth`（預設 0.02 s）、`--dither`（預設 `hp_errfb`）、
`--accel-xy/--vel-xy/--jerk-xy`。完整說明：`python -m mk3s_is.cli translate --help`。
注意：共振頻率目前以 40 Hz / ζ=0.1 測試，實機量測後應以實際值重新轉譯。

### 2. 編譯 MK3S 韌體（產出 `.hex` / `.elf` / `.map` 並驗證）

需求：`avr-gcc` 工具鏈（審查基準 7.3.0）、CMake、Ninja；simavr 為選配。

```bash
# 先取得原廠韌體（腳本會 checkout 基準 commit、套 patch、複製 is_playback.{h,cpp}）
git clone https://github.com/prusa3d/Prusa-Firmware.git ../Prusa-Firmware

./scripts/build_and_verify_mk3s.sh ../Prusa-Firmware
```

腳本依序：checkout 基準 commit → 套用
[`prusa_firmware_changes/prusa_firmware_m2.patch`](prusa_firmware_changes/prusa_firmware_m2.patch)
並複製 `is_playback.{h,cpp}` → 以 `cmake/AnyAvrGcc.cmake` toolchain 編譯
`MK3S_ENGLISH` → 驗證 `is_playback_run` / `is_playback_isr_step` 符號與
`3.14.1-IST` 版本字串 → `avr-size` 與堆疊分析 → simavr 基準（若已安裝）。
產出在 `build_artifacts_m2_v4/`（已被 `.gitignore` 排除）。
**編譯成功不等於可刷機**：刷寫前請先完成審查放行並照操作手冊備份 `M503` 與 Live Z。

### 3. M3 安全空跑（M2 放行後）

把 [`samples/m3_airprint/`](samples/m3_airprint/) 的 4 組檔案（`M3_1X`、`M3_2SQ`、
`M3_3SH`、`M3_4FL`，各含 `.gcode` + `.ist`）複製到 SD 卡根目錄，
依 [`docs/測試操作手冊.md`](docs/測試操作手冊.md) 由簡到難逐關執行。
全部為 Z ≥ 25 mm、不加熱（`M104 S0` / `M140 S0`）、不擠出（E = 0）、原廠加速度。

## 目錄結構

```text
mk3s-offline-input-shaping/
├── README.md
├── LICENSE                            # GNU GPL v3.0
├── .gitignore
├── mk3s_offline_is/                   # Python 轉譯器、模擬器、測試與基準報告
│   ├── FORMAT_v0.1.md                 # .ist v0.1 二進位格式規格書
│   ├── mk3s_is/                       # 核心套件（cli, config, gcode_parser,
│   │                                  #   planner, shaper, pressure_advance,
│   │                                  #   format_ist, sampler, simulator, report）
│   ├── tests/                         # pytest 測試套件
│   ├── m2_bench/                      # simavr 基準（isr_bench.cpp）與堆疊分析
│   └── output/                        # M1/M2 報告、圖表 PNG 與 JSON 數據
├── prusa_firmware_changes/            # Prusa-Firmware f3e0dfd 改動
│   ├── prusa_firmware_m2.patch
│   └── Firmware/
│       ├── is_playback.h
│       └── is_playback.cpp
├── scripts/
│   └── build_and_verify_mk3s.sh       # 一鍵編譯 + 符號/版本/大小/堆疊/simavr 驗證
├── samples/
│   └── m3_airprint/                   # 4 組 M3 安全抬高空跑檔（.gcode + .ist）
└── docs/
    ├── 測試操作手冊.md                 # M3 5 關安全空跑與復原手冊（v4）
    ├── README_M2_V4_FOR_CLAUDE.md     # M2 v4 審查修正與假介面對照表
    ├── real_31min_sweep_summary.json  # 31 分鐘真實檔掃描數據
    ├── python_test_log_v3.txt         # Python 測試紀錄（30 passed / 1 skipped）
    └── pc_verify_log_v3.txt           # PC 閉迴路 C++ 驗證紀錄（12/12 PASS）
```

## 授權與上游致謝

本專案以 **GNU General Public License v3.0** 釋出，見 [`LICENSE`](LICENSE)。

- 韌體改動基於 [prusa3d/Prusa-Firmware](https://github.com/prusa3d/Prusa-Firmware)
  v3.14.1（commit `f3e0dfd481a78b222d2a82752f261adbc5a2c4d7`，GPL v3）。
- Input Shaping 公式（ZV/MZV/EI）參考 [Klipper](https://github.com/Klipper3d/klipper)
  `klippy/extras/shaper_defs.py`（GPL v3），出處已標註於
  `mk3s_offline_is/mk3s_is/shaper.py`。
