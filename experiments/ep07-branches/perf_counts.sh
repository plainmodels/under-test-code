#!/bin/bash
# Count branches and branch mispredictions for the -O0 and -O2 builds on one performance core and one efficiency core.
# Needs root because kernel.perf_event_paranoid is 4 on this machine:  pkexec bash perf_counts.sh > perf_counts.txt
cd "$(dirname "$0")"
for spec in "0 cpu_core" "4 cpu_atom"; do set -- $spec; cpu=$1; pmu=$2
  for o in 0 2; do for args in "random" "sorted" "period 4096" "period 8192" "period 16384" "period 32768"; do
    echo "## cpu=$cpu O$o $args"
    perf stat -x, -e $pmu/branches/u,$pmu/branch-misses/u -- taskset -c $cpu ./branch_O$o $args 2>&1
  done; done
done
