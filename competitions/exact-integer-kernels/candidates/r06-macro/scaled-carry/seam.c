struct row {
    int32_t c[4];
    uint32_t bound, r, pair[4];
};
/* TABLE */

/* Caller supplies the test row. Each product is exact, including for t=-2048. */
static int32_t next_g(int32_t t, int32_t v, int32_t c)
{
    return c + ((v >> 12)*t + (((v & 4095)*t) >> 12));
}

uint32_t seam(uint32_t w, uint32_t index, uint32_t degree)
{
    const struct row *p = rows + index;
    int32_t t = (int32_t)(w & 4095u) - 2048;
    int32_t v = p->c[0];
    if (degree == 4) {
        int32_t h = next_g(t, p->c[3], p->c[2]);
        v = next_g(t, next_g(t, h, p->c[1]), v);
    }
    uint32_t a = (w >= p->bound) ^ (w >> 31);
    const uint32_t *q = p->pair + (a << 1);
    int32_t low = t*(v & 65535);
    int32_t hi = t*(v >> 16) + (low >> 16);
    uint32_t l = ((uint32_t)t * (uint32_t)v) << p->r;
    return (q[0] + (uint32_t)(hi >> (16u-p->r)) - (l < q[1])) >> a;
}
