"""Play the five M3 air-print files through is_playback.cpp. Run in harness/ after building ./h."""
import re
import subprocess

S = "../samples/m3_airprint/"
END = {"M3_1X": "5000,5000,10000,0", "M3_2SQ": "5000,5000,10000,0", "M3_3SH": "5000,5000,10720,0",
       "M3_5FN": "5000,5000,10000,0", "M3_4FL": "5000,5000,10880,0"}


def run(name, *args):
    return subprocess.run(["./h", f"{S}{name}.ist", "P=1", *args], capture_output=True, text=True, timeout=120).stdout


for n, end in END.items():
    o = run(n)
    assert "ret=0 " in o and o.strip().endswith(end), o
o = run("M3_3SH", "p=20000", "r=45000")
assert "ret=0 " in o and o.strip().endswith(END["M3_3SH"]), o
for n, a in (("M3_1X", ("s=10000",)), ("M3_3SH", ("p=20000", "s=27000"))):
    o = run(n, *a)
    t = float(re.search(r"ret=10 t=([\d.]+)ms print_stop=1", o).group(1))
    assert t - float(a[-1][2:]) < 300, o
o = run("M3_5FN", "a=30000,100", "b=45000,120")
assert re.findall(r"^  fan=(\d+)", o, re.M) == ["0", "200", "100", "120", "0"], o
o = run("M3_3SH", "f=100")
assert "ret=9 " in o and "heatoff=1" in o, o
print("M3 air-print playback: all passed")
