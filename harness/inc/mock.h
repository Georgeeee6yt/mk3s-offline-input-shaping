#pragma once
#include <cstdint>
#include <cstring>
#include <cstdio>
#include <cmath>
#include <vector>
#include <string>
#define PROGMEM
#define PSTR(s) s
#define pgm_read_word(p) (*(const uint16_t*)(p))
#define pgm_read_byte(p) (*(const uint8_t*)(p))
#define ATOMIC_BLOCK(x) for(int _a=1;_a;_a=0)
#define ATOMIC_RESTORESTATE 0
#define _BV(b) (1<<(b))
#define INT4 4
#define INTF4 4
#define TMC2130
#define TMC2130_DEDGE_STEPPING
#define UVLO_SUPPORT
#define MESH_BED_LEVELING
enum{X_AXIS,Y_AXIS,Z_AXIS,E_AXIS,NUM_AXIS};
enum{X_STEP_PIN,Y_STEP_PIN,Z_STEP_PIN,E0_STEP_PIN,X_DIR_PIN=10,Y_DIR_PIN,Z_DIR_PIN,E0_DIR_PIN};
#define INVERT_X_DIR 1
#define INVERT_Y_DIR 0
#define INVERT_Z_DIR 1
#define INVERT_E0_DIR 0
#define X_MIN_POS 0
#define X_MAX_POS 255
#define Y_MIN_POS -4
#define Y_MAX_POS 212.5
#define Z_MAX_POS 210
void do_step(int p); void do_dir(int p,int v);
#define TOGGLE(p) do_step(p)
#define WRITE_NC(p,v) do_dir(p,v)
extern uint16_t OCR1A,TCNT1; struct W1C{uint8_t v=0;void operator=(int b){v&=~b;}operator int()const{return v;}};extern W1C EIFR;extern uint8_t EIMSK,PINE;
extern volatile int babystepsTodo[3];
extern bool axis_known_position[3],Stopped; extern uint8_t fanSpeed,print_percent_done_normal; extern uint16_t print_time_remaining_normal;
extern float current_position[4]; struct CS{float axis_steps_per_mm[4];}; extern CS cs;
struct blk110{uint8_t b[110];}; extern blk110 block_buffer[16]; extern uint8_t block_buffer_head,block_buffer_tail;
struct SdFile{FILE*f=0;int reads=0;int readRaw(void*b,int n);void close(){if(f)fclose(f);f=0;}};
struct Card{bool openRawFile(SdFile&s,const char*n){s.f=fopen(n,"rb");return s.f;}}; extern Card card;
struct MBL{bool active;float off;float get_z(float,float){return off;}}; extern MBL mbl;
long st_get_position(int a); void st_set_position(long*p); void plan_set_position_curposXYZE();
void st_synchronize(); void lcd_setstatuspgm(const char*); void lcd_return_to_status(); void lcd_update(int); void manage_heater(); void manage_inactivity(bool); void wdt_reset();
void disable_heater(); void disable_x(); void disable_y(); void disable_e0(); bool get_temp_error(); unsigned long _millis(); void setTargetHotend(float); void setTargetBed(float);
extern bool tmc2130_sg_stop_on_crash; extern uint8_t tmc2130_sg_crash; void crashdet_use_eeprom_setting(); void print_stop(bool,bool);
float degTargetHotend(uint8_t);float degTargetBed();inline float WX=0,WY=0,WS=0;inline void world2machine(float&x,float&y){x=x+WS*y+WX;y=y+WY;}
static inline uint16_t _crc_xmodem_update(uint16_t c,uint8_t d){c^=(uint16_t)d<<8;for(int i=0;i<8;i++)c=(c&0x8000)?(c<<1)^0x1021:c<<1;return c;}
