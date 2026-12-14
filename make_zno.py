"""make_zno.py <outdir>: HSE06 (exact exchange from DFT%XC%HF%RI_RS) for wurtzite ZnO, primitive cell with 2 Zn and 2 O
(CP2K issue cp2k/cp2k#6901), each started from a converged PBE run (SCF_GUESS RESTART).
Geometry: experimental a = 3.250 A, c = 5.207 A, u = 0.382.
Set A, close to the issue: DZVP-MOLOPT-PBE-GTH (BASIS_MOLOPT_UZH), GTH-PBE potentials, ADMM_TYPE ADMMS with admm-dzp.
Set A0: set A without ADMM (6x6x4 only), to separate the error of ADMMS from that of basis and potentials.
Set B, as in our benchmarks: aug-DZVP-MOLOPT-GTH tier 1, GTH-PBE0 potentials, no ADMM.
k meshes 9x9x6 (as in the issue) and 6x6x4, both Monkhorst-Pack with GAMMA_CENTERED, so that the direct gap at Gamma
is on the SCF mesh; the eigenvalues of all mesh points are written by DFT%PRINT%MO_KP (BAND_STRUCTURE with RI_RS
aborts with ADMM).
Writes PBE_<tag>.inp and <tag>.inp for tag ZnO_<A|B>_k<n1><n2><n3>, and for 9x9x6 <tag>_rc20.inp with
INTERACTION_POTENTIAL%CUTOFF_RADIUS 20 A (the default radius leaves atom pairs of the Born-von Karman cell without
an image in the SCF neighbour list)."""
import math, os, sys

out = sys.argv[1]
A, C, U = 3.250, 5.207, 0.382
SETS = {"A": {"basis_file": "BASIS_MOLOPT_UZH", "aux_file": "BASIS_ADMM_UZH",
              "basis": {"Zn": "DZVP-MOLOPT-PBE-GTH-q12", "O": "DZVP-MOLOPT-PBE-GTH-q6"},
              "aux": {"Zn": "admm-dzp-q12", "O": "admm-dzp-q6"},
              "potential": {"Zn": "GTH-PBE-q12", "O": "GTH-PBE-q6"}, "meshes": ((9, 9, 6), (6, 6, 4))},
        "A0": {"basis_file": "BASIS_MOLOPT_UZH", "aux_file": None,
               "basis": {"Zn": "DZVP-MOLOPT-PBE-GTH-q12", "O": "DZVP-MOLOPT-PBE-GTH-q6"},
               "aux": None,
               "potential": {"Zn": "GTH-PBE-q12", "O": "GTH-PBE-q6"}, "meshes": ((6, 6, 4),)},
        "B": {"basis_file": "BASIS_AUG_MOLOPT_GTH", "aux_file": None,
              "basis": {"Zn": "aug-DZVP-MOLOPT-GTH-q12-tier-1", "O": "aug-DZVP-MOLOPT-GTH-q6-tier-1"},
              "aux": None,
              "potential": {"Zn": "GTH-PBE0-q12", "O": "GTH-PBE0-q6"}, "meshes": ((9, 9, 6), (6, 6, 4))}}
PBE = """      &XC_FUNCTIONAL PBE
      &END XC_FUNCTIONAL
"""
HSE06 = """      &HF
        FRACTION 0.25
        &INTERACTION_POTENTIAL
          POTENTIAL_TYPE SHORTRANGE
          OMEGA 0.11
{cutoff_radius}        &END INTERACTION_POTENTIAL
        &RI_RS
          EPS_FILTER 1.0E-10
          &AUTO_RI
            RI_AO_RATIO 3
          &END AUTO_RI
          &GRID_OPTIMIZATION
            MAX_ITER 20
            RS_AO_RATIO 8
          &END GRID_OPTIMIZATION
        &END RI_RS
      &END HF
      &XC_FUNCTIONAL
        &PBE
          SCALE_C 1.0
          SCALE_X 0.0
        &END PBE
        &XWPBE
          SCALE_X -0.25
          SCALE_X0 1.0
          OMEGA 0.11
        &END XWPBE
      &END XC_FUNCTIONAL
"""
ADMMS = """    &AUXILIARY_DENSITY_MATRIX_METHOD
      ADMM_TYPE ADMMS
    &END AUXILIARY_DENSITY_MATRIX_METHOD
"""


def write(project, s, mesh, hse, cutoff_radius=None):
    cell = [[A, 0, 0], [-A / 2, A * math.sqrt(3) / 2, 0], [0, 0, C]]
    frac = [("Zn", (1 / 3, 2 / 3, 0.0)), ("Zn", (2 / 3, 1 / 3, 0.5)), ("O", (1 / 3, 2 / 3, U)),
            ("O", (2 / 3, 1 / 3, U + 0.5))]
    vec = lambda v: " ".join(f"{x:.8f}" for x in v)
    coord = "".join(f"      {e} {vec([sum(f[i] * cell[i][j] for i in range(3)) for j in range(3)])}\n" for e, f in frac)
    admm = hse and s["aux"] is not None
    kinds = "".join(f"    &KIND {el}\n      BASIS_SET {s['basis'][el]}\n"
                    + (f"      BASIS_SET AUX_FIT {s['aux'][el]}\n" if admm else "")
                    + f"      POTENTIAL {s['potential'][el]}\n    &END KIND\n" for el in ("Zn", "O"))
    tag = project.removeprefix("PBE_").removesuffix("_rc20")
    text = f"""&GLOBAL
  PRINT_LEVEL MEDIUM
  PROJECT {project}
  RUN_TYPE ENERGY
&END GLOBAL
&FORCE_EVAL
  METHOD Quickstep
  &DFT
    BASIS_SET_FILE_NAME {s['basis_file']}
{"    BASIS_SET_FILE_NAME " + s['aux_file'] + chr(10) if admm else ""}    POTENTIAL_FILE_NAME POTENTIAL_UZH
    SORT_BASIS EXP
{ADMMS if admm else ""}{"    WFN_RESTART_FILE_NAME PBE_" + tag + "-RESTART.kp" + chr(10) if hse else ""}    &KPOINTS
      SCHEME MONKHORST-PACK {" ".join(map(str, mesh))}
      GAMMA_CENTERED T
      SYMMETRY F
    &END KPOINTS
    &MGRID
      CUTOFF 600
      REL_CUTOFF 60
    &END MGRID
    &QS
      EPS_DEFAULT 1.0E-14
      METHOD GPW
    &END QS
    &SCF
      EPS_EIGVAL 1.0E-11
      EPS_SCF 1.0E-7
      MAX_SCF 200
      SCF_GUESS {"RESTART" if hse else "ATOMIC"}
      ADDED_MOS 8
      &MIXING
        METHOD BROYDEN_MIXING
        ALPHA 0.2
        BETA 0.5
      &END MIXING
{"" if not hse else "      &PRINT" + chr(10) + "        &RESTART OFF" + chr(10) + "        &END RESTART" + chr(10) + "      &END PRINT" + chr(10)}    &END SCF
    &XC
{HSE06.format(cutoff_radius=f"          CUTOFF_RADIUS {cutoff_radius}{chr(10)}" if cutoff_radius else "") if hse else PBE}    &END XC
    &PRINT
      &MO_KP
        UNIT ANGSTROM
      &END MO_KP
    &END PRINT
  &END DFT
  &SUBSYS
    &CELL
      A {vec(cell[0])}
      B {vec(cell[1])}
      C {vec(cell[2])}
    &END CELL
    &COORD
{coord}    &END COORD
{kinds}  &END SUBSYS
&END FORCE_EVAL
"""
    open(f"{out}/{project}.inp", "w").write(text)


os.makedirs(out, exist_ok=True)
for name, s in SETS.items():
    for mesh in s["meshes"]:
        tag = f"ZnO_{name}_k{''.join(map(str, mesh))}"
        write(f"PBE_{tag}", s, mesh, False)
        write(tag, s, mesh, True)
        if mesh == (9, 9, 6):
            write(f"{tag}_rc20", s, mesh, True, 20.0)
