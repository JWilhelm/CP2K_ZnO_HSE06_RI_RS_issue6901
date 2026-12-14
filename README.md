# Wurtzite ZnO, HSE06 with RI-RS exact exchange and k-points in CP2K (issue cp2k/cp2k#6901)

Inputs, outputs and scripts for the reply to https://github.com/cp2k/cp2k/issues/6901. All runs use the CP2K code of pull request https://github.com/cp2k/cp2k/pull/6982 (Hartree-Fock exchange with RI-RS for k-points, `DFT%XC%HF%RI_RS`), on one node with 192 cores (24 MPI ranks x 8 OpenMP threads).

| Run | Files | k mesh | HSE06 gap (eV) | SCF steps | Wall time | Cost (core-hours) | Peak memory per rank |
|---|---|---|---|---|---|---|---|
| Input of the issue, `&RI` replaced by `&RI_RS` with `&AUTO_RI`, start `SCF_GUESS ATOMIC` (TZVP-MOLOPT-PBE-GTH, GTH-PBE, ADMMS with ADMM basis DZVP-MOLOPT-SR-GTH) | `b8/ZnO_issue6901_RI_RS.*` | 9x9x6 | 2.1955 (direct at k = (0, 0, 1/12)) | 18 | 79 s | 4.2 | 3.8 GB |
| Same, restart from a converged PBE wavefunction | `b8/ZnO_issue6901_RI_RS_restart.*`, `b8/PBE_ZnO_issue6901.*` | 9x9x6 | 2.1955 | 13 | 69 s | 3.7 | 3.8 GB |
| A: DZVP-MOLOPT-PBE-GTH, GTH-PBE, ADMMS (ADMM basis admm-dzp-q12 for Zn, admm-dzp-q6 for O) | `b8/ZnO_A_k996.*` | 9x9x6, Γ-centred | 1.8603 (at Γ) | 19 | 44 s | 2.3 | 2.0 GB |
| A0: as A without ADMM | `b8/ZnO_A0_k664.*` | 6x6x4, Γ-centred | 2.0003 (at Γ) | 23 | 50 s | 2.7 | 5.6 GB |
| B: aug-DZVP-MOLOPT-GTH tier 1, GTH-PBE0, no ADMM | `b8/ZnO_B_k996.*` | 9x9x6, Γ-centred | 2.4824 (at Γ) | 35 | 4.4 min | 14.1 | 7.2 GB |

Runs A, A0 and B use the experimental geometry of Kisi and Elcombe, Acta Cryst. C45, 1867 (1989): a = 3.2501 Å, c = 5.2071 Å, u = 0.3817. Cost = wall time x 192 cores.

Folders and files:
- `issue_input/original_input_from_issue.inp`: the input attached to the issue (ZnO.zip), unchanged.
- `issue_input/ZnO_issue6901_RI_RS.inp`: the same input with `&RI` replaced by `&RI_RS`; `b8/ZnO_issue6901_RI_RS.inp` is the input that ran (additionally an empty `&AUTO_RI` and no `&SCREENING`; the two aborts without these changes are in `b8/abort_no_auto_ri/` and `b8/abort_screening/`).
- `b8/`: all inputs, outputs and Slurm logs; `b8/mokp_eigenvalues.tar.xz`: the k-point eigenvalues (MO_KP) from which the gaps are read with `gap_mokp.py`.
- `make_zno.py`: generates the inputs of runs A, A0 and B; `zno_run.sbatch`, `b8/issue_runs.sbatch`: job scripts; `collect_zno.sh`: collects the numbers.

Cluster paths and user names in the outputs are replaced by placeholders; wavefunction and restart files are left out.
