#!/bin/bash
# collect_zno.sh <jobid> ...: one line per CP2K run of the ZnO jobs in the run folder: project, SCF steps, CP2K wall time,
# Slurm step elapsed time, MaxRSS of the largest rank, memory of the whole node (TRESUsageInTot mem of the step,
# 24 ranks on one node), and the gaps from the .mokp file (gap_mokp.py).
module load lang/Python/3.12.3-GCCcore-13.3.0 >/dev/null 2>&1
printf "%-18s %5s %9s %9s %12s %12s  %s\n" run scf cp2k_s elapsed maxrss_rank mem_node gaps
for j in "$@"; do
  t=$(sacct -j $j -n -X -o JobName%30 | tr -d ' '); t=${t%_b8}
  steps=$(sacct -j $j -n -P -o JobID | grep -c "^$j\.[0-9]")
  for step in $(seq 0 $((steps - 1))); do
    # two steps: PBE run, then HSE06; one step: the PBE output existed already, the step is the HSE06 run
    if [ $step = 0 ] && [ $steps = 2 ]; then p=PBE_${t%_rc20}; else p=$t; fi
    line=$(sacct -j $j.$step -n -P -o Elapsed,MaxRSS,TRESUsageInTot)
    IFS='|' read el rss tres <<< "$line"
    mem=$(tr ',' '\n' <<< "$tres" | grep '^mem=' | cut -d= -f2)
    scf=$(grep -a "SCF run converged in" $p.out | awk '{print $6}')
    wall=$(grep -a "^ CP2K    " $p.out | tail -1 | awk '{print $NF}')
    gap=$(OMP_NUM_THREADS=1 python3 gap_mokp.py $p-1_0.mokp | sed 's/.*: direct/direct/; s/(VBM.*//')
    printf "%-18s %5s %9s %9s %12s %12s  %s\n" $p "$scf" "$wall" "$el" "$rss" "$mem" "$gap"
  done
done
