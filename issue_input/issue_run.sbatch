#!/bin/bash
#SBATCH -N 1
#SBATCH --exclusive
#SBATCH --ntasks-per-node=24
#SBATCH --cpus-per-task=8
#SBATCH --no-requeue
#SBATCH -o issue_%x_%j.log
# issue_run.sbatch <project>: one CP2K run of <project>.inp, 24 MPI x 8 OMP.
module load chem CP2K/2026.2-foss-2025b-cpu >/dev/null 2>&1
module load mpi OpenMPI/5.0.8-GCC-14.3.0 >/dev/null 2>&1
G=<scratch>/40_gw_p45_rirs_hartree_fock_kp/0000_build_G
L=<scratch>/54_Claude/gw_p43_rpa_rirs_small_cell_full_kp/0000_build_otus_forces/libint_install
export CP2K_DATA_DIR=$G/source/data OMP_NUM_THREADS=8 OPENBLAS_NUM_THREADS=1
export LD_LIBRARY_PATH=$G/runtime_G4:$G/build/lib:$L/lib:$LD_LIBRARY_PATH
srun $G/runtime_G4/cp2k.psmp -i $1.inp > $1.out 2>&1
echo "$(date +%T) $1 converged $(grep -a -c 'SCF run converged' $1.out)"
