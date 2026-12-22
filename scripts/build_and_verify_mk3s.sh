#!/usr/bin/env bash
# =============================================================================
# build_and_verify_mk3s.sh (M2 v4)
# One-click build + symbol/version/size/stack/simavr verification for MK3S Offline IS
# Target baseline: prusa3d/Prusa-Firmware commit f3e0dfd481a78b222d2a82752f261adbc5a2c4d7
# =============================================================================
set -euo pipefail

FW_DIR="${1:-../Prusa-Firmware}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COMMIT="f3e0dfd481a78b222d2a82752f261adbc5a2c4d7"
# Repo layout: this script lives in scripts/, project files are one level up.
# (Also works from the bundle root / flat handoff folder, where they sit beside it.)
if [[ -f "${SCRIPT_DIR}/../prusa_firmware_changes/prusa_firmware_m2.patch" ]]; then
    REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
else
    REPO_ROOT="${SCRIPT_DIR}"
fi
OUT_DIR="${REPO_ROOT}/build_artifacts_m2_v4"

# Auto-resolve patch & Firmware source paths
if [[ -f "${REPO_ROOT}/prusa_firmware_changes/prusa_firmware_m2.patch" ]]; then
    PATCH_FILE="${REPO_ROOT}/prusa_firmware_changes/prusa_firmware_m2.patch"
    FW_SRC_DIR="${REPO_ROOT}/prusa_firmware_changes/Firmware"
else
    PATCH_FILE="${SCRIPT_DIR}/prusa_firmware_m2.patch"
    FW_SRC_DIR="${SCRIPT_DIR}"
fi

mkdir -p "${OUT_DIR}"

echo "=== [1/6] Checking Prusa-Firmware baseline at ${FW_DIR} ==="
if [[ ! -d "${FW_DIR}/.git" ]]; then
    echo "ERROR: ${FW_DIR} is not a git repo. Clone https://github.com/prusa3d/Prusa-Firmware first."
    exit 1
fi

FW_DIR="$(cd "${FW_DIR}" && pwd)"
pushd "${FW_DIR}" >/dev/null
git checkout -- .
git checkout "${COMMIT}"

echo "=== [2/6] Applying patch (IS_OFFLINE_PLAYBACK & 3.14.1-IST built-in) & copying is_playback.{h,cpp} ==="
git apply "${PATCH_FILE}"
cp "${FW_SRC_DIR}/is_playback.h" Firmware/is_playback.h
cp "${FW_SRC_DIR}/is_playback.cpp" Firmware/is_playback.cpp

echo "=== [3/6] Building MK3S_ENGLISH with cmake/AnyAvrGcc.cmake toolchain ==="
BUILD_DIR="${FW_DIR}/build_is_v4"
rm -rf "${BUILD_DIR}"
cmake -B "${BUILD_DIR}" -G Ninja \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_TOOLCHAIN_FILE="${FW_DIR}/cmake/AnyAvrGcc.cmake" \
    -DCMAKE_EXE_LINKER_FLAGS="-Wl,-Map=${OUT_DIR}/MK3S_ENGLISH.map"
cmake --build "${BUILD_DIR}" --target MK3S_ENGLISH -j"$(nproc)"

ELF_PATH="$(find "${BUILD_DIR}" -name "MK3S_ENGLISH" -type f | head -n 1)"
if [[ -z "${ELF_PATH}" ]]; then
    echo "ERROR: MK3S_ENGLISH ELF not found under ${BUILD_DIR}"
    exit 1
fi

avr-objcopy -O ihex -R .eeprom "${ELF_PATH}" "${OUT_DIR}/MK3S_ENGLISH_IS_v4.hex"
cp "${ELF_PATH}" "${OUT_DIR}/MK3S_ENGLISH_IS_v4.elf"
popd >/dev/null

echo "=== [4/6] Verifying IS_OFFLINE_PLAYBACK symbols & 3.14.1-IST version string ==="
avr-nm -C "${OUT_DIR}/MK3S_ENGLISH_IS_v4.elf" | grep -E "is_playback_(run|isr_step)" | tee "${OUT_DIR}/avr_nm_check.txt"
grep -q "is_playback_run" "${OUT_DIR}/avr_nm_check.txt"
grep -q "is_playback_isr_step" "${OUT_DIR}/avr_nm_check.txt"
strings "${OUT_DIR}/MK3S_ENGLISH_IS_v4.elf" | grep -q "3.14.1-IST"
echo "[PASS] Linked is_playback_run, is_playback_isr_step, and version tag 3.14.1-IST!"

echo "=== [5/6] Measuring Flash/SRAM & Running Nested-ISR Stack Analysis ==="
avr-size -C --mcu=atmega2560 "${OUT_DIR}/MK3S_ENGLISH_IS_v4.elf" | tee "${OUT_DIR}/sizes_v4.txt"
STACK_PY="${REPO_ROOT}/mk3s_offline_is/m2_bench/analyze_stack.py"
[[ -f "${SCRIPT_DIR}/analyze_stack.py" ]] && STACK_PY="${SCRIPT_DIR}/analyze_stack.py"
if [[ -f "${STACK_PY}" ]]; then
    python3 "${STACK_PY}" "${OUT_DIR}/MK3S_ENGLISH_IS_v4.elf" "${OUT_DIR}/stack_analysis_v4.txt"
fi

echo "=== [6/6] Running simavr ATmega2560 Benchmark (if simavr installed) ==="
BENCH_CPP="${REPO_ROOT}/mk3s_offline_is/m2_bench/isr_bench.cpp"
[[ -f "${SCRIPT_DIR}/isr_bench.cpp" ]] && BENCH_CPP="${SCRIPT_DIR}/isr_bench.cpp"
if command -v simavr >/dev/null 2>&1 && [[ -f "${BENCH_CPP}" ]]; then
    avr-g++ -mmcu=atmega2560 -DF_CPU=16000000UL -Os -std=gnu++11 \
        -I"$(dirname "${BENCH_CPP}")" -I"${FW_DIR}/Firmware" \
        "${BENCH_CPP}" -o "${OUT_DIR}/isr_bench.elf"
    timeout 15 simavr -m atmega2560 -f 16000000 "${OUT_DIR}/isr_bench.elf" 2>&1 | tee "${OUT_DIR}/simavr_bench_v4.txt" || true
fi

echo "=== ALL BUILD ARTIFACTS READY IN ${OUT_DIR} ==="
ls -lh "${OUT_DIR}"
