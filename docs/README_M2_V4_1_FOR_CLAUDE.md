# MK3S 離線 IS 播放：M2 第四輪審查修正交付包 v4.1（給 Claude）

日期：2026-12-23
目標基底：**Prusa-Firmware 正式版標籤 `v3.14.1`（commit `74a577bc0e5902767b072ee85f499dc1361bf6ba`，2024-09，GPL v3）**
狀態：**依第四輪審查全數 7 項修正完成；`is_playback.cpp / .h` 原封不動未改動；不附 `.hex`（由審查端編譯）；尚未刷機。**

---

## 一、第四輪審查 7 項「進 M3 前必修」逐項對照

| # | 第四輪審查項目 | v4.1 處理結果 | 驗證狀態 |
|---|---|---|---|
| **1** | patch 損壞（手動刪行未改行號） | 直接採用審查端 `v4_1_修正檔.zip` 內由 `git diff` 產生的 `prusa_firmware_m2.patch`，放置於 `prusa_firmware_changes/prusa_firmware_m2.patch`，移除重複的 `output/m2/prusa_firmware_m2.patch`。 | **沒跑、只檢查過**（沙盒無 `git` 與 Prusa-Firmware 原始碼樹；檔案與審查端提供版本位元組一致） |
| **2** | `build_and_verify_mk3s.sh` 的 LTO 符號與 pipefail 問題 | 直接採用審查端 `v4_1_修正檔.zip` 內的 `build_and_verify_mk3s.sh` 放於根目錄。 | **沒跑、只檢查過**（沙盒無 `avr-gcc` / `cmake` / `simavr`；檔案與審查端提供版本位元組一致） |
| **3** | 基底改用正式版 `v3.14.1`（`74a577bc`） | 腳本、patch 與全部文件基底統一標記為 `v3.14.1`（`74a577bc0e5902767b072ee85f499dc1361bf6ba`）。 | **沒跑、只檢查過**（待審查端以 `avr-gcc` 編譯） |
| **4** | bundle 混入 v3 舊檔 | 單一乾淨 ZIP，每個檔案只留一份；徹底清除 v3 舊手冊、v3 舊腳本、`README_BUNDLE.md`、`README_M2_V3_FOR_CLAUDE.md`、`pc_verify_log_v3.txt`、`python_test_log_v3.txt` 與重複 patch。 | **已檢查清理** |
| **5** | 丟步檢查法無效（StallGuard 無限位開關） | 全部 5 組 `.gcode` 寫入 `G80` 後於 `(50, 50, Z5)` `M0 Mark paper` → `Z25` 播 `M980` → 不執行 `G28` 直接回 `(50, 50, Z5)` `M0 Compare mark`；《測試操作手冊.md》同步改寫並註明 `0.64 mm` 倍數與不適用關卡（0 / 3b / 3d）。 | **實際跑過**（5 組 `.gcode` 與 `.ist` 已生成並通過拆檔與模擬驗證） |
| **6** | 風扇測試檔事件太少、停止／暫停檔太短 | 新增 `M3_5FN`（**183.41 秒**，每 ~20.3 秒一次 `M106 S200`，173.1s 送 `M107`）；`M3_1X` 加長至 **66.57 秒**；`M3_3SH` 加長至 **90.96 秒**。 | **實際跑過**（轉譯 + 擴充版 `check_airprint.py` + `is_playback.cpp` 模擬全過） |
| **7** | 手冊補「沒裝耗材的提示是正常的」 | 已於《測試操作手冊.md》頂部安全聲明與關卡 0 明確補上 `There is no filament loaded.` 屬正常提示、選繼續。 | **已檢查** |

---

## 二、逐項驗證紀錄（「實際跑過」vs.「沒跑、只檢查過」）

### A. 實際跑過（PC 環境 `g++` + `Python 3`）
1. **`is_playback.cpp` / `is_playback.h` 位元組一致性核對**：
   - `is_playback.cpp`：59,420 B，SHA-256 前綴 `69256528...`（與 v4 完全相同，未改動）
   - `is_playback.h`：4,229 B，SHA-256 前綴 `9b7bf62a...`（與 v4 完全相同，未改動）
2. **Claude `harness/` 回歸測試**：
   - `g++ -std=c++17 -O1 -DIS_OFFLINE_PLAYBACK` 編譯 `h.cpp + is_playback.cpp` 0 error。
   - `t4b.py`：`unpark pause sweep bad 0`、`stop sweep bad 0`，停靠／恢復中按停止最慢延遲 **224.0 ms**，風扇 `200 → 100 → 120 → 0` 通過。
   - `u.py`：LCD 卡 5 / 10 / 20 / 30 / 40 ms 時，停靠停前速度全程鎖在 **X 9 / Y 5 mm/s**。
3. **Python 單元測試（`pytest`）**：
   - `mk3s_offline_is/tests/`：**30 passed, 1 skipped（實印檔未掛載）, 0 failed**。
4. **5 組新版 M3 安全抬高空跑檔（`m3_airprint_files/`）雙重驗證**：
   - 全數通過擴充版 `check_airprint.py`（CRC、序號、座標連續性、$Z \ge 25\text{ mm}$、$E = 0$、X/Y 範圍）。
   - 全數以 `is_playback.cpp` 模擬播完（0 步誤差），並實測 `M3_1X` 中途 Stop（200.0 ms）、`M3_3SH` Pause/Resume（0 步誤差）與停靠中 Stop（144.5 ms）與拔卡（`IS Playback ERR` + 關加熱）、`M3_5FN` 風扇 `200 → 100 → 120 → 0`。

### B. 沒跑、只檢查過（交由審查端環境執行）
1. `git apply --check prusa_firmware_changes/prusa_firmware_m2.patch`（直接沿用審查端 `v4_1_修正檔.zip` 檔案）。
2. `./build_and_verify_mk3s.sh <Prusa-Firmware>` 完整 `avr-gcc` 編譯、`avr-size`、`analyze_stack.py` 與 `simavr`（直接沿用審查端 `v4_1_修正檔.zip` 檔案）。

---

## 三、單一交付包標準目錄結構（無舊檔、無重複、無 `.hex`）

```text
mk3s_offline_is_m2_v4_1/
├── README_M2_V4_1_FOR_CLAUDE.md          # 本交付說明
├── 測試操作手冊.md                         # v4.1 M3 安全空跑手冊
├── build_and_verify_mk3s.sh              # 採用審查端 v4.1 修正版
├── prusa_firmware_changes/
│   ├── prusa_firmware_m2.patch           # 採用審查端 v4.1 修正版 (v3.14.1 = 74a577bc)
│   └── Firmware/
│       ├── is_playback.h                 # v4 原檔不動
│       └── is_playback.cpp               # v4 原檔不動
├── m3_airprint_files/
│   ├── M3_1X.gcode / M3_1X.ist           # 66.57 s
│   ├── M3_2SQ.gcode / M3_2SQ.ist         # 20.98 s
│   ├── M3_3SH.gcode / M3_3SH.ist         # 90.96 s
│   ├── M3_5FN.gcode / M3_5FN.ist         # 183.41 s (新增)
│   └── M3_4FL.gcode / M3_4FL.ist         # 268.62 s
└── mk3s_offline_is/
    ├── FORMAT_v0.1.md
    ├── mk3s_is/                          # Python 轉譯器、模擬器與 CLI
    ├── tests/                            # 30 passed / 1 skipped pytest 套件
    └── m2_bench/                         # isr_bench.cpp / analyze_stack.py
```