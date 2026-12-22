; M3 Safe Air-Print Test (Z >= 25 mm, NO HEATING, NO EXTRUSION, Stock Accel)
G21
G90
M83
M104 S0 ; safety: hotend OFF
M140 S0 ; safety: bed OFF
G28 W ; home all
G80 ; mesh bed level
G1 Z25.0 F720 ; safe air-print height >= 25 mm
G1 X50.0 Y50.0 F3000 ; move to start position
; --- MK3S Offline IS Playback (format v0.1, slot=1000us) ---
; Shaper X=ZV(40.0Hz, z=0.10) Y=ZV(40.0Hz, z=0.10) PA_K=0.0000 smooth=0.020s
M980 M3_4FL.ist ; play offline IS timetable
; --- End MK3S Offline IS Playback ---
;TYPE:Custom
M107 ; fan off
M104 S0 ; hotend off
M140 S0 ; bed off
G1 Z45.0 F720 ; lift Z after test
G1 X10.0 Y200.0 F3000 ; present bed
M84 ; disable motors
