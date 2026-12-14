#!/bin/bash
#SBATCH -N 1
#SBATCH --exclusive
#SBATCH --ntasks-per-node=24
#SBATCH --cpus-per-task=8
#SBATCH --no-requeue
#SBATCH -o zno_%x_%j.log
# zno_run.sbatch <tag>: PBE run (writes the wavefunction), then HSE06 with RI-RS restarting from it; 24 MPI x 8 OMP.
module load chem CP2K/2026.2-foss-2025b-cpu >/dev/null 2>&1
module load mpi OpenMPI/5.0.8-GCC-14.3.0 >/dev/null 2>&1
G=<scratch>/40_gw_p45_rirs_hartree_fock_kp/0000_build_G
L=<scratch>/54_Claude/gw_p43_rpa_rirs_small_cell_full_kp/0000_build_otus_forces/libint_install
export CP2K_DATA_DIR=$G/source/data OMP_NUM_THREADS=8 OPENBLAS_NUM_THREADS=1
export LD_LIBRARY_PATH=$G/runtime_G4:$G/build/lib:$L/lib:$LD_LIBRARY_PATH
t=$1; p=PBE_${t%_rc20}
grep -a -q "PROGRAM ENDED AT" $p.out 2>/dev/null || srun $G/runtime_G4/cp2k.psmp -i $p.inp > $p.out 2>&1
echo "$(date +%T) $p converged $(grep -a -c 'SCF run converged' $p.out)"
srun $G/runtime_G4/cp2k.psmp -i $t.inp > $t.out 2>&1
echo "$(date +%T) $t converged $(grep -a -c 'SCF run converged' $t.out)"
