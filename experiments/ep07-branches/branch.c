/* The famous loop: add up the elements of an array that are 128 or more.
     ./branch random            32,768 random bytes
     ./branch sorted            the same bytes, sorted
     ./branch frac F            a fraction F (0..1) of the elements random, the rest always 200
     ./branch period K          a random pattern of K values (0 or 255), repeated to fill the array
   Prints: nanoseconds per element, and the sum. Build at several optimisation levels to compare. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#define N 32768
static uint64_t rng = 88172645463325252ULL;
static uint64_t rnd(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; }
static int cmp(const void *a, const void *b) { return *(const int *)a - *(const int *)b; }
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1e9 + t.tv_nsec; }
int main(int argc, char **argv) {
    static int data[N]; const char *mode = argc > 1 ? argv[1] : "random";
    for (int i = 0; i < N; i++) data[i] = rnd() % 256;
    if (!strcmp(mode, "sorted")) qsort(data, N, sizeof(int), cmp);
    else if (!strcmp(mode, "frac")) { double f = atof(argv[2]); for (int i = 0; i < N; i++) if ((rnd() % 1000000) >= f * 1000000) data[i] = 200; }
    else if (!strcmp(mode, "period")) { int k = atoi(argv[2]); static int pat[N]; for (int i = 0; i < k; i++) pat[i] = (rnd() & 1) ? 255 : 0; for (int i = 0; i < N; i++) data[i] = pat[i % k]; }
    int reps = 6000; double best = 1e30; long long sum = 0;
    for (int t = 0; t < 3; t++) {
        sum = 0; double t0 = now();
        for (int r = 0; r < reps; r++)
            for (int i = 0; i < N; i++)
                if (data[i] >= 128) sum += data[i];
        double dt = (now() - t0) / ((double)reps * N); if (dt < best) best = dt;
    }
    printf("%.4f %lld\n", best, sum);
    return 0;
}
