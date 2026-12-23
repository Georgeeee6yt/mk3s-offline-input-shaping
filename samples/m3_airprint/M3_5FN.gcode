; M3 Safe Air-Print Test (v4.1): M3_5FN - 3-min fan scaling test (M106 S200 every ~20s, end M107, Stage 3c)
; Safety: Z >= 25 mm, NO HEATING (M104 S0 / M140 S0), NO EXTRUSION (E = 0), Stock Accel (1800/1200)
; IMPORTANT: Place paper under nozzle ONLY AFTER G80 finishes!
G21
G90
M83
M104 S0 ; safety: hotend OFF
M140 S0 ; safety: bed OFF
M107 ; safety: fan OFF
G28 W ; home all without mesh bed level
G80 ; mesh bed leveling (do NOT place paper before G80 finishes)
G1 Z5 F720
G1 X50 Y50 F3000
M0 Mark paper ; place paper under nozzle, mark cross, press knob
G1 Z25 F720
; --- MK3S Offline IS Playback (format v0.1, slot=1000us) ---
; Shaper X=ZV(40.0Hz, z=0.10) Y=ZV(40.0Hz, z=0.10) PA_K=0.0000 smooth=0.020s
M980 M3_5FN.ist ; play offline IS timetable
; --- End MK3S Offline IS Playback ---
;TYPE:Custom
M107 ; fan off
M104 S0 ; hotend off
M140 S0 ; bed off
G1 Z25 F720
G1 X50 Y50 F3000 ; do NOT G28 before comparing mark
G1 Z5 F720
M0 Compare mark ; nozzle should return directly over the cross mark
G1 Z45 F720 ; lift Z safely after comparison
G1 X10 Y200 F3000 ; present bed
M84 ; disable motors
