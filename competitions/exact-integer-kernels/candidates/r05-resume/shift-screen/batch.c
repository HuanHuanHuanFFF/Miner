/* Outside entry.c: access the pinned integer reference from one ctypes call. */
#ifdef _WIN32
__declspec(dllexport)
#endif
void batch(int fn, const uint32_t *input, uint32_t *out, uint32_t len)
{
    for (uint32_t i = 0; i < len; ++i) {
        uint32_t w = input[i];
        out[i] = fn == 0 ? eik_exp(w) : fn == 1 ? eik_sigmoid(w) : eik_tanh(w);
    }
}
