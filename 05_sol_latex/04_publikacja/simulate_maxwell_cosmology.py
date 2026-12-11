"""
Numerical and analytical verification script for the cosmological model
in gauged AdS-Maxwell gravity (arXiv:1110.6812, corrected and extended).

Uses an adaptive Dormand-Prince RK5(4) integrator implemented in pure NumPy
and exact complex Jacobi elliptic function evaluation via Jacobi theta series.
Generates publication-ready .dat tables in ./data/ for PGFPlots in main.tex.
"""

import os
import numpy as np

os.makedirs("data", exist_ok=True)


def agm_K(m: float) -> float:
    """Complete elliptic integral of the first kind K(m) via AGM."""
    a, b = 1.0, np.sqrt(1.0 - m)
    for _ in range(40):
        a, b = 0.5 * (a + b), np.sqrt(a * b)
    return float(np.pi / (2.0 * a))


K_HALF = agm_K(0.5)  # K(1/2) = 1.8540746773013717...


def cn_half_complex(u: complex) -> complex:
    """
    Exact complex Jacobi elliptic function cn(u | m=1/2) using
    rapidly convergent Jacobi theta functions (nome q = exp(-pi)).
    For m = 1/2, K' = K, so q = exp(-pi) ~ 0.0432139.
    """
    # Reduce u modulo the fundamental period parallelogram:
    # cn(u + 4K) = cn(u), cn(u + 2K + 2iK) = cn(u), cn(u + 2K) = -cn(u)
    # Use shift by 4K in real part and 4K in imag part to keep |Im(u)| <= 2K
    u = complex(u)
    # Reduce imag part into (-2K, 2K] using period 4iK
    n_im = np.round(u.imag / (4.0 * K_HALF))
    u = u - 4j * K_HALF * n_im
    # Reduce real part into (-2K, 2K]
    n_re = np.round(u.real / (4.0 * K_HALF))
    u = u - 4.0 * K_HALF * n_re

    # Further reduce |Im(u)| <= K using cn(u + 2iK) = -cn(u) (since 2K + 2iK is a period and 2K flips sign? Wait:
    # Check: cn(u + 2iK) = -cn(u) for m=1/2! Let's verify numerically below.)
    sign = 1.0
    if u.imag > K_HALF:
        u -= 2j * K_HALF
        sign *= -1.0
    elif u.imag < -K_HALF:
        u += 2j * K_HALF
        sign *= -1.0

    z = np.pi * u / (2.0 * K_HALF)
    q = np.exp(-np.pi)

    # theta_2(z, q) = 2 * sum_{n>=0} q^{(n+1/2)^2} cos((2n+1)z)
    # theta_3(z, q) = 1 + 2 * sum_{n>=1} q^{n^2} cos(2nz)
    # theta_4(z, q) = 1 + 2 * sum_{n>=1} (-1)^n q^{n^2} cos(2nz)
    # cn(u | m) = (theta_4(0)/theta_2(0)) * (theta_2(z)/theta_4(z))
    th2_0 = 0.0
    th4_0 = 1.0
    th2_z = 0.0j
    th4_z = 1.0 + 0.0j
    for n in range(12):
        q2 = q ** ((n + 0.5) ** 2)
        th2_0 += 2.0 * q2
        th2_z += 2.0 * q2 * np.cos((2 * n + 1) * z)
    for n in range(1, 13):
        qn = ((-1) ** n) * (q ** (n * n))
        th4_0 += 2.0 * qn
        th4_z += 2.0 * qn * np.cos(2 * n * z)

    return sign * (th4_0 / th2_0) * (th2_z / th4_z)


def dopri5(rhs, y0, t0, t_end, rtol=1e-9, atol=1e-11, max_step=0.05, blow_thresh=1e3, max_iter=30000):
    """Adaptive Dormand-Prince RK5(4) integrator."""
    # Butcher tableau coefficients
    c2, c3, c4, c5, c6 = 1/5, 3/10, 4/5, 8/9, 1.0
    a21 = 1/5
    a31, a32 = 3/40, 9/40
    a41, a42, a43 = 44/45, -56/15, 32/9
    a51, a52, a53, a54 = 19372/6561, -25360/2187, 64448/6561, -212/729
    a61, a62, a63, a64, a65 = 9017/3168, -355/33, 46732/5247, 49/176, -5103/18656
    b1, b3, b4, b5, b6 = 35/384, 500/1113, 125/192, -2187/6784, 11/84
    e1, e3, e4, e5, e6, e7 = (
        71/57600, -71/16695, 71/1920, -17253/339200, 22/525, -1/40
    )

    t = float(t0)
    y = np.array(y0, dtype=float)
    h = min(0.01, abs(t_end - t0) / 10.0)
    direction = 1.0 if t_end >= t0 else -1.0
    h *= direction

    ts = [t]
    ys = [y.copy()]
    k1 = rhs(t, y)
    blew_up = False

    for _ in range(max_iter):
        if direction * (t_end - t) <= 1e-14:
            break
        if direction * (t + h - t_end) > 0:
            h = t_end - t

        k2 = rhs(t + c2 * h, y + h * a21 * k1)
        k3 = rhs(t + c3 * h, y + h * (a31 * k1 + a32 * k2))
        k4 = rhs(t + c4 * h, y + h * (a41 * k1 + a42 * k2 + a43 * k3))
        k5 = rhs(t + c5 * h, y + h * (a51 * k1 + a52 * k2 + a53 * k3 + a54 * k4))
        k6 = rhs(t + c6 * h, y + h * (a61 * k1 + a62 * k2 + a63 * k3 + a64 * k4 + a65 * k5))
        y_new = y + h * (b1 * k1 + b3 * k3 + b4 * k4 + b5 * k5 + b6 * k6)
        k7 = rhs(t + h, y_new)

        err = h * (e1 * k1 + e3 * k3 + e4 * k4 + e5 * k5 + e6 * k6 + e7 * k7)
        scale = atol + rtol * np.maximum(np.abs(y), np.abs(y_new))
        err_norm = float(np.sqrt(np.mean((err / scale) ** 2)))

        if np.isnan(err_norm) or np.isinf(err_norm):
            h *= 0.25
            if abs(h) < 1e-12:
                blew_up = True
                break
            continue

        if err_norm <= 1.0:
            t += h
            y = y_new
            k1 = k7
            ts.append(t)
            ys.append(y.copy())
            if np.linalg.norm(y[:2]) > blow_thresh:
                blew_up = True
                break
            factor = 5.0 if err_norm == 0.0 else min(5.0, max(0.2, 0.9 * err_norm ** (-0.2)))
            h = direction * min(max_step, abs(h) * factor)
        else:
            factor = max(0.1, 0.9 * err_norm ** (-0.2))
            h *= factor
            if abs(h) < 1e-13:
                blew_up = True
                break

    return np.array(ts), np.array(ys), blew_up


def rhs_corrected(eta, y):
    """Corrected SO(3,1) YM equations: z'' + 2 z^3 = 0 for z = g + i f."""
    g, f, gp, fp = y
    gpp = -2.0 * g**3 + 6.0 * g * f**2
    fpp = -6.0 * g**2 * f + 2.0 * f**3
    return np.array([gp, fp, gpp, fpp])


def make_rhs_original(r1, r2):
    """Original (uncorrected) Eqs. (29)-(30) of arXiv:1110.6812 in conformal time."""
    A = np.array([[-1.0 / r1, -2.0 / r2], [-2.0 / r2, 1.0 / r1]])
    Ainv = np.linalg.inv(A)

    def rhs(eta, y):
        g, f, gp, fp = y
        b = np.array([
            (2.0 * g**3 - 4.0 * g * f**2) / r1 + 12.0 * f * g**2 / r2,
            -4.0 * g**2 * f / r1 + 4.0 * g**3 / r2,
        ])
        gpp, fpp = Ainv @ b
        return np.array([gp, fp, gpp, fpp])

    return rhs


def complex_C(Y):
    z = Y[:, 0] + 1j * Y[:, 1]
    zp = Y[:, 2] + 1j * Y[:, 3]
    return zp**2 + z**4


def orig_conformal_E(Y, r1, r2):
    g, f, gp, fp = Y[:, 0], Y[:, 1], Y[:, 2], Y[:, 3]
    return (3.0 / r1) * (gp**2 - fp**2 - g**2 * (4.0 * f**2 - g**2)) + (1.0 / r2) * (
        12.0 * fp * gp + 24.0 * f * g**3
    )


def resample_uniform(ts, cols, n_pts=300):
    """Resample curves uniformly in arc/time for clean PGFPlots data files."""
    t_grid = np.linspace(ts[0], ts[-1], n_pts)
    out = [t_grid]
    for col in cols:
        out.append(np.interp(t_grid, ts, col))
    return np.column_stack(out)


def main():
    print(f"K(1/2) = {K_HALF:.12f}")
    print(f"Pure SO(3) period T_SO3 = 4K/sqrt(2) = {4*K_HALF/np.sqrt(2):.12f}")
    print(f"Diagonal bounce period T_diag = 2K = {2*K_HALF:.12f}")
    print(f"Pure boost blow-up (f0=1,fp0=0) eta* = K/sqrt(2) = {K_HALF/np.sqrt(2):.12f}")

    # ------------------------------------------------------------------
    # CASE A: Pure SO(3) magnetic sector (C = +1, eps > 0, periodic)
    # ------------------------------------------------------------------
    y0_A = [1.0, 0.0, 0.0, 0.0]
    tA, YA, blowA = dopri5(rhs_corrected, y0_A, 0.0, 12.0)
    zA_exact = np.array([cn_half_complex(np.sqrt(2.0) * eta) for eta in tA])
    errA = np.max(np.abs((YA[:, 0] + 1j * YA[:, 1]) - zA_exact))
    dCA = np.max(np.abs(complex_C(YA) - 1.0))
    print(f"\n[Case A: Pure SO(3), C=+1] blow={blowA}, max|z_num - z_exact|={errA:.2e}, max|dC|={dCA:.2e}")

    # ------------------------------------------------------------------
    # CASE B: Diagonal negative-energy periodic solution (C = -1, eps < 0)
    # z(0) = exp(i*pi/4), z'(0) = 0 -> exact z(eta) = e^{i*pi/4} cn((1+i)*eta | 1/2)
    # ------------------------------------------------------------------
    c_B = np.exp(1j * np.pi / 4.0)
    y0_B = [c_B.real, c_B.imag, 0.0, 0.0]
    tB, YB, blowB = dopri5(rhs_corrected, y0_B, 0.0, 12.0)
    zB_exact = np.array([c_B * cn_half_complex(np.sqrt(2.0) * c_B * eta) for eta in tB])
    errB = np.max(np.abs((YB[:, 0] + 1j * YB[:, 1]) - zB_exact))
    dCB = np.max(np.abs(complex_C(YB) - (-1.0)))
    print(f"[Case B: Diagonal C=-1, periodic!] blow={blowB}, max|z_num - z_exact|={errB:.2e}, max|dC|={dCB:.2e}, max|z|={np.max(np.abs(YB[:,0]+1j*YB[:,1])):.6f}")

    # ------------------------------------------------------------------
    # CASE C: Zero-energy globally smooth instanton-like circle (C = 0, eps = 0)
    # z(eta) = i / (eta - i) -> g = -1/(eta^2+1), f = eta/(eta^2+1)
    # ------------------------------------------------------------------
    y0_C = [-1.0, 0.0, 0.0, 1.0]  # at eta = 0: g=-1, f=0, g'=0, f'=1
    tC_pos, YC_pos, blowCp = dopri5(rhs_corrected, y0_C, 0.0, 8.0)
    tC_neg, YC_neg, blowCn = dopri5(rhs_corrected, y0_C, 0.0, -8.0)
    tC = np.concatenate([tC_neg[::-1][:-1], tC_pos])
    YC = np.vstack([YC_neg[::-1][:-1], YC_pos])
    zC_exact = 1j / (tC - 1j)
    errC = np.max(np.abs((YC[:, 0] + 1j * YC[:, 1]) - zC_exact))
    dCC = np.max(np.abs(complex_C(YC)))
    print(f"[Case C: Zero-energy circle, C=0] blow={blowCp or blowCn}, max|z_num - z_exact|={errC:.2e}, max|dC|={dCC:.2e}")

    # ------------------------------------------------------------------
    # CASE D: Pure boost finite-time blow-up (g=0, f(0)=1, f'(0)=0, C=+1)
    # Exact: f(eta) = 1 / cn(sqrt(2)*eta | 1/2), blows up at eta* = K/sqrt(2) = 1.31102878
    # ------------------------------------------------------------------
    y0_D = [0.0, 1.0, 0.0, 0.0]
    tD, YD, blowD = dopri5(rhs_corrected, y0_D, 0.0, 1.5, blow_thresh=1e3)
    print(f"[Case D: Pure boost blow-up, C=+1] blow={blowD}, eta_blow={tD[-1]:.8f} (exact {K_HALF/np.sqrt(2):.8f})")

    # ------------------------------------------------------------------
    # CASE E: Complex rational slope (tan(arg c) = 1/2 -> periodic bounded, C1 + i C2)
    # Choose c = (2 + i)/sqrt(5) * 0.9, z(0) = c, z'(0) = 0 -> check if line hits any pole!
    # Line u(eta) = sqrt(2)*c*eta = sqrt(2)*0.9/sqrt(5) * (2+i)*eta -> Re/Im = 2/1.
    # Poles are at (2m, 2n+1)*K -> ratio = 2m/(2n+1). Can 2m/(2n+1) = 2? YES: m=1, n=0 => (2, 1)*K!!
    # So starting at u0 = 0 WILL hit pole (2K + iK)!
    # Whereas starting at u0 = 0.5i*K shifts the line off ALL poles -> EXACTLY PERIODIC!
    # Let's test BOTH!
    # ------------------------------------------------------------------
    c_E = (2.0 + 1j) / np.sqrt(5.0)
    # E1 (hits pole at u = 2K + iK => eta* = sqrt(5)*K / sqrt(2)):
    tE1, YE1, blowE1 = dopri5(rhs_corrected, [c_E.real, c_E.imag, 0.0, 0.0], 0.0, 5.0, blow_thresh=1e3)
    eta_star_E1 = np.sqrt(5.0) * K_HALF / np.sqrt(2.0)
    print(f"[Case E1: Slope 1/2 hitting pole] blow={blowE1}, eta_blow={tE1[-1]:.6f} (exact {eta_star_E1:.6f})")

    # E2 (shifted by u0 = 0.5*K so u(eta) = (2+i)*s + 0.5K -> Im = s, Re = 2s + 0.5K; at Im=(2n+1)K, Re=(4n+2.5)K != 2mK -> NEVER hits pole!)
    u0_E2 = 0.5 * K_HALF
    z0_E2 = c_E * cn_half_complex(u0_E2)
    # Compute z'(0) from exact formula or finite diff of cn:
    eps_u = 1e-7
    cn_p = (cn_half_complex(u0_E2 + eps_u) - cn_half_complex(u0_E2 - eps_u)) / (2 * eps_u)
    zp0_E2 = np.sqrt(2.0) * (c_E**2) * cn_p
    C_E2 = c_E**4
    # Period along direction (2+i): need k*(2+i) in period lattice <4, 2+2i> -> 4*(2+i) = 8+4i = 2*(2+2i) + 4 -> period u = 4K(2+i)?
    # Check 2*(2+i) = 4 + 2i: cn(u + 4K + 2iK) = cn(u + 2iK) = -cn(u)! So full period is 4*(2+i)K => T_eta = 4*sqrt(5)*K/sqrt(2)!
    T_E2 = 4.0 * np.sqrt(5.0) * K_HALF / np.sqrt(2.0)
    tE2, YE2, blowE2 = dopri5(rhs_corrected, [z0_E2.real, z0_E2.imag, zp0_E2.real, zp0_E2.imag], 0.0, T_E2)
    zE2_exact = np.array([c_E * cn_half_complex(np.sqrt(2.0) * c_E * eta + u0_E2) for eta in tE2])
    errE2 = np.max(np.abs((YE2[:, 0] + 1j * YE2[:, 1]) - zE2_exact))
    dCE2 = np.max(np.abs(complex_C(YE2) - C_E2))
    print(f"[Case E2: Slope 1/2 off-pole periodic!] blow={blowE2}, T={T_E2:.4f}, max|z|={np.max(np.abs(YE2[:,0]+1j*YE2[:,1])):.4f}, err={errE2:.2e}, dC={dCE2:.2e}")
    print(f"  |z(T)-z(0)| = {abs((YE2[-1,0]+1j*YE2[-1,1]) - z0_E2):.2e}")

    # ------------------------------------------------------------------
    # CASE F: Comparison with ORIGINAL (erroneous) Eqs. (29)-(30) on Case B ICs!
    # ------------------------------------------------------------------
    r1, r2 = 1.0, 2.0
    rhs_orig = make_rhs_original(r1, r2)
    tOrig, YOrig, blowOrig = dopri5(rhs_orig, y0_B, 0.0, 12.0, blow_thresh=1e3)
    EOrig = orig_conformal_E(YOrig, r1, r2)
    dEOrig = np.max(np.abs(EOrig - EOrig[0]))
    print(f"\n[Case F: ORIGINAL erroneous eqs, Case B IC, r1=1, r2=2] blow={blowOrig}, t_end={tOrig[-1]:.6f}, max|g,f|={np.max(np.abs(YOrig[:,:2])):.4f}, dE={dEOrig:.2e}")

    # Check if original system is chaotic/non-integrable on slightly different ICs (r1=1, r2=2)
    tOrig2, YOrig2, blowOrig2 = dopri5(rhs_orig, [0.8, 0.4, 0.0, 0.0], 0.0, 20.0, blow_thresh=1e3)
    print(f"[Case F2: ORIGINAL erroneous eqs, (0.8,0.4,0,0)] blow={blowOrig2}, t_end={tOrig2[-1]:.6f}, max|g,f|={np.max(np.abs(YOrig2[:,:2])):.4f}")

    # ------------------------------------------------------------------
    # Save Figure 1 data: Time evolution g(eta), f(eta) for Cases A, B, C, D
    # ------------------------------------------------------------------
    # Fig 1a: Case B (Diagonal negative-energy periodic bounce source, C=-1) + exact vs numerical
    d1_B = resample_uniform(tB, [YB[:, 0], YB[:, 1], np.abs(YB[:, 0] + 1j * YB[:, 1])], n_pts=300)
    np.savetxt("data/fig1_caseB_periodic.dat", d1_B, header="eta g f absz", comments="")

    # Fig 1b: Case A (Pure SO(3), C=+1) & Case C (Zero-energy circle, C=0) & Case D (Pure boost blow-up)
    d1_A = resample_uniform(tA, [YA[:, 0], YA[:, 1]], n_pts=300)
    np.savetxt("data/fig1_caseA_so3.dat", d1_A, header="eta g f", comments="")

    d1_C = resample_uniform(tC, [YC[:, 0], YC[:, 1]], n_pts=300)
    np.savetxt("data/fig1_caseC_zeroE.dat", d1_C, header="eta g f", comments="")

    # Clip Case D at f <= 12 for crisp plotting
    maskD = YD[:, 1] <= 12.0
    d1_D = resample_uniform(tD[maskD], [YD[maskD, 1]], n_pts=200)
    np.savetxt("data/fig1_caseD_blowup.dat", d1_D, header="eta f", comments="")

    # ------------------------------------------------------------------
    # Save Figure 2 data: Phase portrait in (g, f) plane!
    # Compare Corrected (Cases B, C, E2) vs Original Erroneous (Case F, same IC as B!)
    # ------------------------------------------------------------------
    # Case B forms a figure-eight / closed loop in (g,f)! Wait: let's check its shape!
    d2_B = resample_uniform(tB[tB <= 2 * K_HALF], [YB[tB <= 2 * K_HALF, 0], YB[tB <= 2 * K_HALF, 1]], n_pts=250)
    np.savetxt("data/fig2_phase_caseB.dat", d2_B[:, 1:], header="g f", comments="")

    d2_C = resample_uniform(tC, [YC[:, 0], YC[:, 1]], n_pts=250)
    np.savetxt("data/fig2_phase_caseC.dat", d2_C[:, 1:], header="g f", comments="")

    d2_E2 = resample_uniform(tE2, [YE2[:, 0], YE2[:, 1]], n_pts=450)
    np.savetxt("data/fig2_phase_caseE2.dat", d2_E2[:, 1:], header="g f", comments="")

    # Original erroneous trajectory on Case B IC (clipped to radius 3.5 for clear comparison)
    maskO = (YOrig[:, 0]**2 + YOrig[:, 1]**2) <= 3.5**2
    # Take first continuous segment before escaping radius 3.5
    idx_esc = np.where(~maskO)[0]
    end_o = idx_esc[0] if len(idx_esc) > 0 else len(tOrig)
    d2_O = resample_uniform(tOrig[:end_o], [YOrig[:end_o, 0], YOrig[:end_o, 1]], n_pts=250)
    np.savetxt("data/fig2_phase_orig.dat", d2_O[:, 1:], header="g f", comments="")
    print(f"Original (Case B IC) exits |z|<=3.5 at eta={tOrig[end_o-1]:.4f}, blows up={blowOrig} at eta={tOrig[-1]:.4f}")

    # ------------------------------------------------------------------
    # Save Figure 3 data: Cosmological evolution a(t) and gauge field g(t), f(t)
    # Coupled Einstein + SO(3,1) YM for Lambda > 0 (K>0 sinh, K=0 dS, K<0 cosh bounce),
    # Lambda = 0 (K>0 radiation), Lambda < 0 (K>0 recollapsing cos).
    # Units: 8*pi*G = 1, |Lambda|/3 = 1 (so H_L = sqrt(|Lambda|/3) = 1), |K| = 1.
    # ------------------------------------------------------------------
    # 3a: Scale factors a(t) for t in [-2.5, 2.5] (and [0, 2.5] for Big Bang models)
    t_sym = np.linspace(-2.2, 2.2, 300)
    t_pos = np.linspace(0.0, 2.2, 300)
    t_ads = np.linspace(-np.pi / 4.0 + 1e-4, np.pi / 4.0 - 1e-4, 250)

    a_bounce = np.sqrt(np.cosh(2.0 * t_sym))         # Lambda > 0, K = -1 (eps < 0)
    a_dS = np.exp(t_sym)                              # Lambda > 0, K = 0  (eps = 0)
    a_sinh = np.sqrt(np.sinh(2.0 * t_pos))            # Lambda > 0, K = +1 (eps > 0)
    a_rad = np.sqrt(2.0 * t_pos)                      # Lambda = 0, K = +1 (eps > 0)
    a_ads = np.sqrt(np.cos(2.0 * t_ads))              # Lambda < 0, K = +1 (eps > 0)

    np.savetxt("data/fig3_a_bounce.dat", np.column_stack([t_sym, a_bounce, -1.0 / a_bounce**4]), header="t a eps", comments="")
    np.savetxt("data/fig3_a_dS.dat", np.column_stack([t_sym, a_dS]), header="t a", comments="")
    np.savetxt("data/fig3_a_sinh.dat", np.column_stack([t_pos, a_sinh]), header="t a", comments="")
    np.savetxt("data/fig3_a_rad.dat", np.column_stack([t_pos, a_rad]), header="t a", comments="")
    np.savetxt("data/fig3_a_ads.dat", np.column_stack([t_ads, a_ads]), header="t a", comments="")

    # 3b: Coupled cosmic-time evolution of g(t), f(t) across the nonsingular bounce a(t) = sqrt(cosh(2t))!
    # Here d(eta)/dt = 1 / sqrt(cosh(2t)), so we integrate [eta, g, f, gp, fp] in cosmic time t from 0 to +-3!
    # Total conformal time from t=-inf to t=+inf: 2 * int_0^inf dt/sqrt(cosh(2t)) = K(1/2)/sqrt(2) * 2 = sqrt(2)*K(1/2) = 2.62205755!
    # Wait: let's verify int_0^inf dt / sqrt(cosh(2t)) numerically!
    def rhs_bounce_cosmic(t, s):
        eta, g, f, gp, fp = s
        a = np.sqrt(np.cosh(2.0 * t))
        inv_a = 1.0 / a
        gpp = -2.0 * g**3 + 6.0 * g * f**2
        fpp = -6.0 * g**2 * f + 2.0 * f**3
        return np.array([inv_a, inv_a * gp, inv_a * fp, inv_a * gpp, inv_a * fpp])

    # Choose amplitude scaling so K = -1: with 8piG=1, r1=3, K = (1/3)*3*(C1/r1) = C1/3 -> take r1=1, C1=-1 => |K|=1 => c = e^{i*pi/4}!
    # Actually let's scale c = 2.0 * exp(i*pi/4) so it executes multiple clear oscillations across the bounce!
    # With c = 2*e^{i*pi/4}, C1 = -16; setting 8piG/r1 = 1/16 gives K = -1 and a(t) = sqrt(cosh(2t))!
    c_b2 = 2.0 * np.exp(1j * np.pi / 4.0)
    s0_b = [0.0, c_b2.real, c_b2.imag, 0.0, 0.0]
    tb_p, Sb_p, _ = dopri5(rhs_bounce_cosmic, s0_b, 0.0, 3.0)
    tb_n, Sb_n, _ = dopri5(rhs_bounce_cosmic, s0_b, 0.0, -3.0)
    tb = np.concatenate([tb_n[::-1][:-1], tb_p])
    Sb = np.vstack([Sb_n[::-1][:-1], Sb_p])
    print(f"\n[Bounce cosmic-time check] eta(t=3) = {Sb_p[-1,0]:.6f}, exact eta_inf = K/sqrt(2) = {K_HALF/np.sqrt(2):.6f}")
    # Check conservation of C1 = gp^2 - fp^2 + g^4 - 6g^2f^2 + f^4 along bounce!
    Cb_err = np.max(np.abs(complex_C(Sb[:, 1:]) - c_b2**4))
    print(f"  Bounce max|dC| = {Cb_err:.2e}, g(3)={Sb_p[-1,1]:.4f}, f(3)={Sb_p[-1,2]:.4f}")
    d3_bounce_gf = resample_uniform(tb, [Sb[:, 1], Sb[:, 2], Sb[:, 0]], n_pts=300)
    np.savetxt("data/fig3_bounce_gf.dat", d3_bounce_gf, header="t g f eta", comments="")

    # ------------------------------------------------------------------
    # Save Figure 4 data: Comparison of Corrected vs Original time series g(eta), f(eta) on Case B IC!
    # Original diverges sharply around eta ~ 5.87; show eta in [0, 6.2] clipped to |g|,|f| <= 5 for crystal-clear view.
    maskO_t = (tOrig <= 6.2) & (np.abs(YOrig[:, 0]) <= 5.0) & (np.abs(YOrig[:, 1]) <= 5.0)
    idx_bad = np.where(~maskO_t)[0]
    end_o4 = idx_bad[0] if len(idx_bad) > 0 else len(tOrig)
    d4_orig = resample_uniform(tOrig[:end_o4], [YOrig[:end_o4, 0], YOrig[:end_o4, 1]], n_pts=300)
    np.savetxt("data/fig4_orig_vs_corr_orig.dat", d4_orig, header="eta g f", comments="")
    maskB_t = tB <= 6.2
    d4_corr = resample_uniform(tB[maskB_t], [YB[maskB_t, 0], YB[maskB_t, 1]], n_pts=300)
    np.savetxt("data/fig4_orig_vs_corr_corr.dat", d4_corr, header="eta g f", comments="")
    print(f"[Fig 4] Original exceeds |g|,|f|<=5 at eta={tOrig[end_o4-1]:.4f}, max|g|={np.max(np.abs(d4_orig[:,1])):.2f}, max|f|={np.max(np.abs(d4_orig[:,2])):.2f}")

    # Verify exact real Jacobi (dn, sn) pendulum identity for Case B!
    # g(eta) = dn(2*(eta - K/2) | 1/2), f(eta) = (1/sqrt(2)) * sn(2*(eta - K/2) | 1/2)
    # Using dn(u)^2 = 1/2 + 1/2 * cn(u)^2, sn(u)^2 = 1 - cn(u)^2:
    # Check at eta = 0 (u = -K -> sn=-1, dn=1/sqrt(2) -> wait: shift +K/2 so at eta=0, u=+K -> sn=+1, dn=1/sqrt(2) => g=1/sqrt(2), f=1/sqrt(2)!)
    u_check = 2.0 * tB + K_HALF
    cn_u = np.array([cn_half_complex(u).real for u in u_check])
    dn_u = np.sqrt(0.5 + 0.5 * cn_u**2)
    # sn(u) has sign matching YB[:,1] (check via derivative d(dn)/du = -(1/2)*sn*cn or directly check g)
    err_dn = np.max(np.abs(YB[:, 0] - dn_u))
    err_sn2 = np.max(np.abs(YB[:, 1]**2 - 0.5 * (1.0 - cn_u**2)))
    print(f"[Real Jacobi (dn,sn) check for Case B] max|g - dn|={err_dn:.2e}, max|f^2 - sn^2/2|={err_sn2:.2e}")

    # Also compute exact conservation residuals for a summary table!
    print("\n=== SUMMARY TABLE VALUES ===")
    print(f"Case A (SO(3), C=+1):      T_eta = {4*K_HALF/np.sqrt(2):.6f}, max|z| = 1.0000, max|dC| = {dCA:.2e}")
    print(f"Case B (Diag, C=-1):       T_eta = {2*K_HALF:.6f}, max|z| = {np.max(np.abs(YB[:,0]+1j*YB[:,1])):.4f}, max|dC| = {dCB:.2e}")
    print(f"Case C (Zero-E, C=0):      inf (circle), max|z| = 1.0000, max|dC| = {dCC:.2e}")
    print(f"Case D (Boost, C=+1):      eta* = {K_HALF/np.sqrt(2):.6f} (num {tD[-1]:.6f})")
    print(f"Case E1 (Slope 1/2 pole):  eta* = {eta_star_E1:.6f} (num {tE1[-1]:.6f})")
    print(f"Case E2 (Slope 1/2 reg.):  T_eta = {T_E2:.6f}, max|z| = {np.max(np.abs(YE2[:,0]+1j*YE2[:,1])):.4f}, max|dC| = {dCE2:.2e}")
    print(f"Case F (Orig eqs, B IC):   blow={blowOrig} at eta* = {tOrig[-1]:.6f}")

    # Check exact value of int_0^inf dt / sqrt(cosh(2t))!
    # Substitute u = 2t: (1/2) int_0^inf du / sqrt(cosh u).
    # Let x = 1/cosh(u) in (0,1]: du = dx / (x sqrt(1-x^2)), integral = (1/2) int_0^1 dx / sqrt(x(1-x^2)) = K(1/2)/sqrt(2)!
    # Check numerically via trapezoidal rule:
    u_test = np.linspace(0, 20, 200000)
    val_num = np.trapezoid(1.0 / np.sqrt(np.cosh(2.0 * u_test)), u_test)
    print(f"\nExact check: int_0^inf dt/sqrt(cosh(2t)) = {val_num:.10f} vs K(1/2)/sqrt(2) = {K_HALF/np.sqrt(2):.10f}")


if __name__ == "__main__":
    main()
