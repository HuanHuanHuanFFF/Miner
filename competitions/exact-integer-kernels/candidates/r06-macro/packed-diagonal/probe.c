#include <stdint.h>

uint32_t ordinary17(uint32_t x, uint32_t y)
{
    uint32_t p = x * y;
    uint32_t word = p >> 15u;
    return word;
}

uint32_t negacyclic17(uint32_t x, uint32_t y)
{
    uint32_t a = x & 65535u;
    uint32_t b = y & 65535u;
    uint32_t aa = x >> 16u;
    uint32_t bb = y >> 16u;
    uint32_t p = a * b;
    uint32_t ph = p >> 16u;
    uint32_t q = aa * b;
    uint32_t t1 = q + ph;
    uint32_t l1 = t1 & 65535u;
    uint32_t qh = t1 >> 16u;
    uint32_t tt = a * bb;
    uint32_t t2 = tt + l1;
    uint32_t th = t2 >> 16u;
    uint32_t pl = p & 65535u;
    uint32_t zlo = t2 << 16u;
    uint32_t lo = zlo | pl;
    uint32_t hh = aa * bb;
    uint32_t h1 = hh + qh;
    uint32_t hi = h1 + th;
    uint32_t high_fold = hi >> 2u;
    uint32_t biased = lo + 65536u;
    uint32_t carry_pred = biased < lo;
    uint32_t carry = carry_pred;
    uint32_t borrow_pred = biased < high_fold;
    uint32_t borrow = borrow_pred;
    uint32_t cent_low = biased - high_fold;
    uint32_t cent_hi0 = hi + carry;
    uint32_t cent_hi1 = cent_hi0 - borrow;
    uint32_t cent_hi = cent_hi1 & 3u;
    uint32_t hi_lane = cent_hi << 15u;
    uint32_t lo_lane = cent_low >> 17u;
    uint32_t diag = hi_lane | lo_lane;
    return diag;
}

uint32_t gift_constant_exp(uint32_t w, uint32_t v)
{
    uint32_t r = w - 3228041216u;
    uint32_t range_bad = r >= 32768u;
    if (range_bad) return 0u;
    uint32_t packed_v = v << 17u;
    uint32_t x = r | packed_v;
    uint32_t a = x & 65535u;
    uint32_t b = 393217u & 65535u;
    uint32_t aa = x >> 16u;
    uint32_t bb = 393217u >> 16u;
    uint32_t p = a * b;
    uint32_t ph = p >> 16u;
    uint32_t q = aa * b;
    uint32_t t1 = q + ph;
    uint32_t l1 = t1 & 65535u;
    uint32_t qh = t1 >> 16u;
    uint32_t tt = a * bb;
    uint32_t t2 = tt + l1;
    uint32_t th = t2 >> 16u;
    uint32_t pl = p & 65535u;
    uint32_t zlo = t2 << 16u;
    uint32_t lo = zlo | pl;
    uint32_t hh = aa * bb;
    uint32_t h1 = hh + qh;
    uint32_t hi = h1 + th;
    uint32_t high_fold = hi >> 2u;
    uint32_t biased = lo + 65536u;
    uint32_t carry_pred = biased < lo;
    uint32_t carry = carry_pred;
    uint32_t borrow_pred = biased < high_fold;
    uint32_t borrow = borrow_pred;
    uint32_t cent_low = biased - high_fold;
    uint32_t cent_hi0 = hi + carry;
    uint32_t cent_hi1 = cent_hi0 - borrow;
    uint32_t cent_hi = cent_hi1 & 3u;
    uint32_t hi_lane = cent_hi << 15u;
    uint32_t lo_lane = cent_low >> 17u;
    uint32_t diag = hi_lane | lo_lane;
    uint32_t answer = 1020940085u - diag;
    return answer;
}

uint32_t gift_row_exp(uint32_t w, uint32_t v, uint32_t y)
{
    uint32_t r = w - 3228041216u;
    uint32_t range_bad = r >= 32768u;
    if (range_bad) return 0u;
    uint32_t packed_v = v << 17u;
    uint32_t x = r | packed_v;
    uint32_t a = x & 65535u;
    uint32_t b = y & 65535u;
    uint32_t aa = x >> 16u;
    uint32_t bb = y >> 16u;
    uint32_t p = a * b;
    uint32_t ph = p >> 16u;
    uint32_t q = aa * b;
    uint32_t t1 = q + ph;
    uint32_t l1 = t1 & 65535u;
    uint32_t qh = t1 >> 16u;
    uint32_t tt = a * bb;
    uint32_t t2 = tt + l1;
    uint32_t th = t2 >> 16u;
    uint32_t pl = p & 65535u;
    uint32_t zlo = t2 << 16u;
    uint32_t lo = zlo | pl;
    uint32_t hh = aa * bb;
    uint32_t h1 = hh + qh;
    uint32_t hi = h1 + th;
    uint32_t high_fold = hi >> 2u;
    uint32_t biased = lo + 65536u;
    uint32_t carry_pred = biased < lo;
    uint32_t carry = carry_pred;
    uint32_t borrow_pred = biased < high_fold;
    uint32_t borrow = borrow_pred;
    uint32_t cent_low = biased - high_fold;
    uint32_t cent_hi0 = hi + carry;
    uint32_t cent_hi1 = cent_hi0 - borrow;
    uint32_t cent_hi = cent_hi1 & 3u;
    uint32_t hi_lane = cent_hi << 15u;
    uint32_t lo_lane = cent_low >> 17u;
    uint32_t diag = hi_lane | lo_lane;
    uint32_t answer = 1020940085u - diag;
    return answer;
}
