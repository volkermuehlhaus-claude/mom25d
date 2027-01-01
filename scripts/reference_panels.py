"""2-D reference of plates.py. Two thick bars in one dielectric, the lower one wider by margin on both sides, charges +q / -q.
Edge charge e of  C = eps (A / h + perimeter * e), in units of eps. Constant charge per panel, integrals in closed form."""
import numpy as np

def graded(a, b, small, grow):
    """Points from a to b, short at both ends"""
    half, s, steps = (b - a) / 2, small, []
    while sum(steps) + s < half:
        steps.append(s); s *= grow
    left = a + np.r_[0, np.cumsum(steps)]
    return np.r_[left, (a + b) / 2, (a + b - left)[::-1]]

def bar(x0, x1, z0, z1, xs_bottom, xs_top, small, grow):
    zs = graded(z0, z1, small, grow)
    out = [np.c_[xs_bottom, np.full(len(xs_bottom), z0)], np.c_[np.full(len(zs), x1), zs],
           np.c_[xs_top[::-1], np.full(len(xs_top), z1)], np.c_[np.full(len(zs), x0), zs[::-1]]]
    return np.concatenate([np.stack([p[:-1], p[1:]], 1) for p in out])

def edge_charge(w, h, m, t_low, t_high, small, grow):
    face = graded(0, w, small, grow)
    top_of_low = np.r_[-m + graded(0, m, small, grow)[:-1], face, w + graded(0, m, small, grow)[1:]]
    upper = bar(0, w, h, h + t_high, face, face, small, grow)
    lower = bar(-m, w + m, -t_low, 0, graded(-m, w + m, small, grow), top_of_low, small, grow)
    p = np.concatenate([lower, upper]); which = np.r_[np.zeros(len(lower)), np.ones(len(upper))]
    d = p[:, 1] - p[:, 0]; L = np.hypot(*d.T); d = d / L[:, None]; c = p.mean(1)
    r = c[:, None] - p[None, :, 0]
    u = (r * d[None]).sum(2); v = r[..., 0] * d[None, :, 1] - r[..., 1] * d[None, :, 0]
    def F(s):                                     # integral of ln sqrt(s^2 + v^2)
        q = s * s + v * v
        return 0.5 * s * np.log(np.where(q > 0, q, 1)) - s + v * np.arctan2(s, v)
    v = np.where(abs(v) < 1e-13, 0, abs(v))
    G = -(F(u) - F(u - L[None])) / (2 * np.pi)
    n = len(p)
    A = np.zeros((n + 1, n + 1)); A[:n, :n] = G; A[:n, n] = 1; A[n, :n] = L
    q = np.linalg.solve(A, np.r_[which, 0])[:n]
    return ((q * L)[which == 1].sum() - w / h) / 2, n

if __name__ == "__main__":
    # converges with the panels; the values that test_plate_capacitor of mom25d uses are 2.93, 3.44, 2.63, 2.07
    for w, h, m in ((10, .04, .3), (10, .04, 3), (10, .15, 3), (30, .4, 3)):
        print(f"width {w} film {h} margin {m}: " + ", ".join(f"{edge_charge(w, h, m, 1, 1, h / k, g)[0]:.3f}" for k, g in ((4, 1.3), (10, 1.2), (20, 1.12))))
