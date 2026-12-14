#!/bin/bash
#SBATCH -N 1
#SBATCH --exclusive
#SBATCH --ntasks-per-node=24
#SBATCH --cpus-per-task=8
#SBATCH --no-requeue
#SBATCH -o issue_%x_%j.log
# issue_run.sbatch <project> ...: CP2K runs of <project>.inp one after the other, 24 MPI x 8 OMP.
module load chem CP2K/2026.2-foss-2025b-cpu >/dev/null 2>&1
module load mpi OpenMPI/5.0.8-GCC-14.3.0 >/dev/null 2>&1
B=<scratch>/40_gw_p45_rirs_hartree_fock_kp/0000_build_A2
L=<scratch>/54_Claude/gw_p43_rpa_rirs_small_cell_full_kp/0000_build_otus_forces/libint_install
export CP2K_DATA_DIR=$B/source_A2/data OMP_NUM_THREADS=8 OPENBLAS_NUM_THREADS=1
export LD_LIBRARY_PATH=$B/runtime_b8:$L/lib:$LD_LIBRARY_PATH
CP2K=$B/runtime_b8/cp2k.psmp
for p in "$@"; do srun $CP2K -i $p.inp > $p.out 2>&1
echo "$(date +%T) $p converged $(grep -a -c "SCF run converged" $p.out)"; done
