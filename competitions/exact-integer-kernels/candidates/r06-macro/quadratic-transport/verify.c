/* Diagnostic TU only. The reference is the exact frozen parent C + bank,
   compiled separately with its own types and table. */
#include "core.c"
extern uint32_t parent(uint32_t w, uint32_t fn);
typedef uint32_t (*entry)(uint32_t);

uint32_t span(uint32_t g, uint32_t *counts)
{
    static const entry hot[] = {hot_exp, hot_sigmoid, hot_tanh};
    static const entry full[] = {full_exp, full_sigmoid, full_tanh};
    uint32_t f = g >> 1;
    for (uint32_t x = 0x3f400000u; x < 0x3f800000u; ++x) {
        uint32_t w = x | (g << 31);
        uint32_t y = parent(w, f), a = hot[f](w), b = full[f](w);
        if (!y || y != b || (a && a != y)) return w;
        ++counts[a == 0];
    }
    return 0;
}
