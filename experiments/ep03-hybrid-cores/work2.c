/* Three fixed jobs on one thread; prints seconds taken, the CPU it finished on and a checksum.
   Build: gcc -O3 -mavx2 -mfma -o work2 work2.c
   Run:   ./work2 int|mem|vec
     int  a chain of integer shifts and xors: each step needs the previous one, nothing touches memory
     mem  pointer chasing through a 256 MB table in random order: almost every step is a cache miss
     vec  y = a*x + y over arrays that fit in the first-level cache: wide vector arithmetic */
#define _GNU_SOURCE
#include <sched.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + t.tv_nsec / 1e9; }
static uint64_t rng = 88172645463325252ULL;
static uint64_t next(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; }

__attribute__((noinline)) static void axpy(float *restrict y, const float *restrict x, float a, int n) {
    for (int i = 0; i < n; i++) y[i] = a * x[i] + y[i] * 0.5f;
}

int main(int argc, char **argv) {
    const char *mode = argc > 1 ? argv[1] : "int"; double t0, t1; uint64_t sum = 0;
    if (!strcmp(mode, "int")) {
        uint64_t x = 88172645463325252ULL; t0 = now();
        for (uint64_t i = 0; i < 600000000ULL; i++) { x ^= x << 13; x ^= x >> 7; x ^= x << 17; sum += x & 0xff; }
        t1 = now();
    } else if (!strcmp(mode, "mem")) {
        uint32_t n = 1u << 26, *p = malloc((size_t)n * 4);            /* 64M entries x 4 bytes = 256 MB */
        for (uint32_t i = 0; i < n; i++) p[i] = i;
        for (uint32_t i = n - 1; i > 0; i--) { uint32_t j = next() % i, t = p[i]; p[i] = p[j]; p[j] = t; }   /* one big cycle */
        uint32_t k = 0; t0 = now();
        for (uint32_t i = 0; i < 12000000u; i++) { k = p[k]; sum += k & 0xff; }
        t1 = now(); free(p);
    } else {
        enum { N = 2048 }; static float x[N] __attribute__((aligned(32))), y[N] __attribute__((aligned(32)));
        for (int i = 0; i < N; i++) { x[i] = (float)(i % 17) * 0.25f; y[i] = 0.0f; }
        t0 = now();
        for (int r = 0; r < 12000000; r++) { float a = 1.0f / (float)(1 + (r & 7)); axpy(y, x, a, N); }
        t1 = now(); for (int i = 0; i < N; i++) sum += (uint64_t)y[i];
    }
    printf("%.4f %d %llu\n", t1 - t0, sched_getcpu(), (unsigned long long)sum);
    return 0;
}
