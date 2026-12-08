/* LVGL settings for the browser build: the display's own lv_conf.h, minus the
 * simulator's desktop parts (same overrides as the Android previews). */
#ifndef GAUGE_WASM_LV_CONF_H
#define GAUGE_WASM_LV_CONF_H
#include LV_DISPLAY_CONF   /* the display repo's own lv_conf.h, path set by build.sh */
#undef LV_USE_SDL
#define LV_USE_SDL 0
#undef LV_LOG_PRINTF
#define LV_LOG_PRINTF 0
#undef LV_USE_LOG
#define LV_USE_LOG 0
#undef LV_USE_ASSERT_MEM_INTEGRITY
#define LV_USE_ASSERT_MEM_INTEGRITY 0
#undef LV_USE_ASSERT_OBJ
#define LV_USE_ASSERT_OBJ 0
#undef LV_USE_SYSMON
#define LV_USE_SYSMON 0
#undef LV_USE_PERF_MONITOR
#define LV_USE_PERF_MONITOR 0
#endif
