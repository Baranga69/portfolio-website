/* Browser bridge for the gauge's UI: the same headless engine as the Android
 * app's previews (app/screens/.../gauge_jni.c), exported to JavaScript. One
 * 466 x 466 RGB565 frame in direct mode; JS copies it to a canvas. */
#include <stdint.h>
#include <stdbool.h>
#include "lvgl.h"
#include "ui.h"
#include "ui_journey.h"

#define SIZE 466
#define EXPORT(name) __attribute__((export_name(#name)))

extern uint32_t js_now(void) __attribute__((import_module("env"), import_name("now")));

static lv_display_t *display;
static uint16_t frame[SIZE * SIZE] __attribute__((aligned(4)));
static bool frame_ready;

static uint32_t tick_ms(void) { return js_now(); }

static void flush_cb(lv_display_t *d, const lv_area_t *area, uint8_t *px)
{
    (void)area; (void)px;
    if (lv_display_flush_is_last(d)) frame_ready = true;
    lv_display_flush_ready(d);
}

EXPORT(gauge_init) void gauge_init(void)
{
    if (display) return;
    lv_init();
    lv_tick_set_cb(tick_ms);
    display = lv_display_create(SIZE, SIZE);
    lv_display_set_color_format(display, LV_COLOR_FORMAT_RGB565);
    lv_display_set_buffers(display, frame, NULL, sizeof(frame), LV_DISPLAY_RENDER_MODE_DIRECT);
    lv_display_set_flush_cb(display, flush_cb);
    ui_init();
}
EXPORT(gauge_screen_count) int gauge_screen_count(void) { return (int)ui_screen_count(); }
EXPORT(gauge_screen_current) int gauge_screen_current(void) { return (int)ui_screen_current(); }
EXPORT(gauge_screen_name) const char *gauge_screen_name(int i) { return ui_screen_name((size_t)i); }
EXPORT(gauge_show) void gauge_show(int i) { ui_journey_stop(); ui_show((size_t)i); }
EXPORT(gauge_journey_start) void gauge_journey_start(void) { ui_journey_start(); }
EXPORT(gauge_journey_stop) void gauge_journey_stop(void) { ui_journey_stop(); }
EXPORT(gauge_journey_step) int gauge_journey_step(void) { return ui_journey_step(); }
EXPORT(gauge_journey_caption) const char *gauge_journey_caption(int s) { return ui_journey_caption(s); }
EXPORT(gauge_run) int gauge_run(void)
{
    uint32_t wait = lv_timer_handler();
    return wait == LV_NO_TIMER_READY ? -1 : (int)wait;
}
EXPORT(gauge_frame) uint16_t *gauge_frame(void) { return frame; }
EXPORT(gauge_take_frame) int gauge_take_frame(void)
{
    if (!frame_ready) return 0;
    frame_ready = false;
    return 1;
}
