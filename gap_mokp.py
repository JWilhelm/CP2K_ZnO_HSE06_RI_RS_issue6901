"""gap_mokp.py <file.mokp> ...: band gaps from the k-point MO file of DFT%PRINT%MO_KP (eigenvalues in Hartree).
Prints the direct gap at Gamma, the minimum gap over the k points of the file (with the k points of the VBM and the
CBM) and the number of k points. A state counts as occupied when its occupation exceeds half the maximum."""
import sys

HA_EV = 27.211386


def read_mokp(path):
    """[(k, eigenvalues, occupations)] for all k points and spins of a .mokp file."""
    kpoints, points, block = {}, [], None
    lines = open(path).read().split("\n")
    for i, line in enumerate(lines):
        if line.startswith("# KPOINT_LIST"):
            j = i + 1
            while not lines[j].startswith("#"):
                f = lines[j].split()
                kpoints[int(f[0])] = tuple(float(x) for x in f[1:4])
                j += 1
        elif line.startswith("# BEGIN_KPOINT_SPIN"):
            block = {"k": kpoints[int(line.split()[-2])], "e": [], "o": []}
            points.append(block)
            target = None
        elif block is not None and line.startswith("# EIGENVALUES"):
            target = block["e"]
        elif block is not None and line.startswith("# OCCUPATIONS"):
            target = block["o"]
        elif block is not None and line.startswith("#"):
            target = None
        elif block is not None and target is not None and line.strip():
            target.extend(float(x) for x in line.split())
    return points


for path in sys.argv[1:]:
    points = read_mokp(path)
    occ_max = max(o for p in points for o in p["o"])
    vbm, cbm, gamma = (-1e9, None), (1e9, None), None
    for p in points:
        v = max(e for e, o in zip(p["e"], p["o"]) if o > 0.5 * occ_max)
        c = min(e for e, o in zip(p["e"], p["o"]) if o <= 0.5 * occ_max)
        vbm, cbm = max(vbm, (v, p["k"])), min(cbm, (c, p["k"]))
        if all(abs(x) < 1e-8 for x in p["k"]):
            gamma = c - v
    g = "-" if gamma is None else f"{gamma * HA_EV:.4f}"
    print(f"{path}: direct gap at Gamma {g} eV, minimum gap {(cbm[0] - vbm[0]) * HA_EV:.4f} eV "
          f"(VBM at {vbm[1]}, CBM at {cbm[1]}), {len(points)} k points x spins")
