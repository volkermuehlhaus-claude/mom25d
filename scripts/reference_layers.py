"""2-D reference of film_permittivity.py: finite volumes on a graded grid, two thick bars with charges +q / -q, a film with
its own permittivity between them (ef; e0 elsewhere). Half of the symmetric cross-section. C per length in units of eps0."""
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import splu
def grid(marks, small, grow, far):
    marks = sorted(marks); out = [np.array([marks[0]])]
    def one(length): 
        s, n = small, []
        while sum(n) + s < length: n.append(s); s *= grow
        return np.cumsum(n)
    for a, b in zip(marks, marks[1:]):
        half = (b - a) / 2; left = one(half) if half > small else np.array([])
        out.append(np.r_[a + left, (a + b) / 2, (b - left)[::-1], b])
    g = np.unique(np.round(np.concatenate(out), 9)); tail = one(far)
    return g, tail
def capacitance_per_length(w, h, m, tl, th, ef, e0, small, grow, far=400):
    x, tail = grid([0, w / 2, w / 2 + m], small, grow, far); x = np.r_[x, x[-1] + tail]
    z, tail = grid([-tl, 0, h, h + th], small, grow, far); z = np.r_[(z[0] - tail)[::-1], z, z[-1] + tail]
    nx, nz = len(x), len(z); X, Z = np.meshgrid(x, z, indexing="ij"); tol = 1e-7
    low = (X <= w / 2 + m + tol) & (Z >= -tl - tol) & (Z <= tol); up = (X <= w / 2 + tol) & (Z >= h - tol) & (Z <= h + th + tol)
    zc = (z[1:] + z[:-1]) / 2; eps = np.where((zc > 0) & (zc < h), ef, e0)
    dx, dz = np.diff(x), np.diff(z); idx = np.arange(nx * nz).reshape(nx, nz)
    hx = np.r_[dx / 2, 0] + np.r_[0, dx / 2]; he = np.r_[dz * eps / 2, 0] + np.r_[0, dz * eps / 2]
    gx = (he[None] / dx[:, None]); gz = hx[:, None] * (eps / dz)[None]
    i = np.r_[idx[:-1].ravel(), idx[:, :-1].ravel()]; j = np.r_[idx[1:].ravel(), idx[:, 1:].ravel()]; g = np.r_[gx.ravel(), gz.ravel()]
    N = nx * nz; A = csr_matrix((np.r_[g, g, -g, -g], (np.r_[i, j, i, j], np.r_[i, j, j, i])), (N, N))
    L, U = low.ravel(), up.ravel(); free = ~(L | U)        # floating pair: potentials from +-q
    a = lambda s: np.asarray(A[free][:, s].sum(1)).ravel()
    lu = splu(A[free][:, free].tocsc()); M = np.zeros((2, 2))
    for c, s in enumerate((L, U)):
        phi = np.zeros(N); phi[s] = 1; phi[free] = lu.solve(-a(s)); q = A @ phi; M[:, c] = q[L].sum(), q[U].sum()
    # far boundary is insulating, so the charges are +-q already
    return 2 * M[1, 1]
if __name__ == "__main__":
    from reference_panels import edge_charge
    for h, m in ((0.04, 5), (0.1, 0.6)):        # one dielectric: against the panels
        for k in (8, 20):
            C = capacitance_per_length(10, h, m, 1, 1, 1, 1, h / k, 1.15)
            print(f"film {h} margin {m}: edge charge {(C - 10 / h) / 2:.3f}, panels {edge_charge(10, h, m, 1, 1, h / 12, 1.17)[0]:.3f}")
