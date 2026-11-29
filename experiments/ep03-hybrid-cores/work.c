/* Fixed amount of integer work on one thread; prints seconds taken and the CPU it finished on.
   Build: gcc -O2 -o work work.c    Run: ./work [iterations] */
#define _GNU_SOURCE
#include <sched.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

int main(int argc, char **argv) {
    uint64_t n = argc > 1 ? strtoull(argv[1], 0, 10) : 600000000ULL, x = 88172645463325252ULL, sum = 0;
    struct timespec a, b;
    clock_gettime(CLOCK_MONOTONIC, &a);
    for (uint64_t i = 0; i < n; i++) { x ^= x << 13; x ^= x >> 7; x ^= x << 17; sum += x & 0xff; }
    clock_gettime(CLOCK_MONOTONIC, &b);
    printf("%.4f %d %llu\n", (b.tv_sec - a.tv_sec) + (b.tv_nsec - a.tv_nsec) / 1e9, sched_getcpu(), (unsigned long long)sum);
    return 0;
}
