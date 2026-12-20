/* Time one memory access as the data grows from 4 KB to 512 MB.
   The data is an array of 64-byte nodes (one cache line each). Each node holds the index of the next one to visit.
     random order:      a single random cycle through all nodes, so the next address cannot be predicted
     sequential order:  node i points to node i+1
   Build: gcc -O2 -o chase chase.c      Run: ./chase random|seq [huge]     (pin with taskset)
   Prints one line per size: bytes  nanoseconds_per_access */
#define _GNU_SOURCE
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <time.h>

typedef struct { uint64_t next; uint64_t pad[7]; } node;          /* 64 bytes */
static uint64_t rng = 88172645463325252ULL;
static uint64_t rnd(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; }
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1e9 + t.tv_nsec; }

int main(int argc, char **argv) {
    int random = argc < 2 || strcmp(argv[1], "seq") != 0, huge = argc > 2 && !strcmp(argv[2], "huge");
    size_t max = 512u << 20;
    node *a = mmap(0, max, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (a == MAP_FAILED) return 1;
    if (huge) madvise(a, max, MADV_HUGEPAGE);
    memset(a, 0, max);                                             /* touch every page before timing */
    for (size_t bytes = 4096; bytes <= max; bytes = bytes < 16384 ? bytes * 2 : (bytes * 3 / 2) & ~(size_t)4095) {   /* x2, then x1.5 in whole pages */
        size_t n = bytes / sizeof(node);
        if (random) {                                              /* Sattolo's algorithm: one cycle through all n nodes */
            uint64_t *p = malloc(n * 8);
            for (size_t i = 0; i < n; i++) p[i] = i;
            for (size_t i = n - 1; i > 0; i--) { size_t j = rnd() % i; uint64_t t = p[i]; p[i] = p[j]; p[j] = t; }
            for (size_t i = 0; i < n; i++) a[i].next = p[i];
            free(p);
        } else for (size_t i = 0; i < n; i++) a[i].next = (i + 1) % n;
        size_t steps = n * 4 < 4000000 ? 4000000 : n * 2; if (steps > 20000000) steps = 20000000;
        double best = 1e30;
        for (int r = 0; r < 3; r++) {
            uint64_t k = 0; double t0 = now();
            for (size_t i = 0; i < steps; i++) k = a[k].next;
            double dt = (now() - t0) / steps; if (dt < best) best = dt;
            if (k > n) return 2;
        }
        printf("%zu %.3f\n", bytes, best); fflush(stdout);
    }
    return 0;
}
