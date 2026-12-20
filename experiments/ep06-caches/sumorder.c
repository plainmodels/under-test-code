/* Add up the same 50 million numbers twice: in order, and in a random order. Same numbers, same total.
   Build: gcc -O2 -o sumorder sumorder.c     Run: taskset -c 0 ./sumorder
   Prints: seconds in order, seconds in random order, the two totals */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
static uint64_t rng = 88172645463325252ULL;
static uint64_t rnd(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; }
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + t.tv_nsec / 1e9; }
int main(void) {
    size_t n = 50000000; uint64_t *v = malloc(n * 8); uint32_t *order = malloc(n * 4);
    for (size_t i = 0; i < n; i++) { v[i] = rnd() & 0xffff; order[i] = (uint32_t)i; }
    double best_a = 1e9, best_b = 1e9; uint64_t sa = 0, sb = 0;
    for (int r = 0; r < 3; r++) { double t = now(); sa = 0; for (size_t i = 0; i < n; i++) sa += v[order[i]]; t = now() - t; if (t < best_a) best_a = t; }
    for (size_t i = n - 1; i > 0; i--) { size_t j = rnd() % (i + 1); uint32_t t = order[i]; order[i] = order[j]; order[j] = t; }
    for (int r = 0; r < 3; r++) { double t = now(); sb = 0; for (size_t i = 0; i < n; i++) sb += v[order[i]]; t = now() - t; if (t < best_b) best_b = t; }
    printf("%.3f %.3f %llu %llu\n", best_a, best_b, (unsigned long long)sa, (unsigned long long)sb);
    return 0;
}
