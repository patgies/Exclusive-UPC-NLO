"""
Exact t-integrated coherent cross section sigma(gamma Pb -> Upsilon(1S) Pb) from the amplitude at fixed
impact parameter F(b) (H. Mantysaari, subnucleondiffraction/docs/t_integrated_vm_production):

    A(Delta) = 2 pi int b db J0(b Delta) F(b),     dsigma/dt = |A(Delta)|^2 / (16 pi),   t = -Delta^2
    sigma(W) = int_{|t_min|}^inf d|t| dsigma/dt,   |t_min| = (m_N M_V^2 / W^2)^2

F(b) = the code in proton mode with the Pb dipole at one b as dipole file and sigma0/2 = 1 GeV^-2
(cpp/submit_Fb_upsilon.sh, output in cpp/output/transverse/Fb/).

The b profile is built as in cpp/src/b_integral.cpp, so that int d^2b F(b) = the b-integrated Pb amplitude:
- b_tail = the b where A T_A(b) sigma0/2 = 1 (fit dependent through sigma0/2: 27.8 GeV^-1 for Bal+SD,
  33.1 GeV^-1 for the parent dipole, 33.5 GeV^-1 for NLO-BK);
- b <= b_last (last file below b_tail): the F(b) files (cubic spline);
- b >= b_tail: dilute tail A T_A(b) A_p, with A_p the proton amplitude of the same fit;
- in between: linear interpolation;
- the qqg columns are non-linear in N, so their tail gets an extra T_A(b)^2 piece fixed by the b-integrated file.

Usage:  W, sigma = sigma_exact('parent')  ->  sigma['LO'], sigma['NLO'] in nb  (NLO scheme 'squared')
"""
import os
import numpy as np
from scipy import integrate, optimize, special
from scipy.interpolate import CubicSpline

import plotting_functions as pf

dir_path_T = os.path.dirname(os.path.realpath(__file__)) + r'/../cpp/output/transverse/'

A = 208
M_V = 9.46030
M_N = 0.938
FMGEV = 0.1973269804
R_WS = (1.12 * A**(1/3) - 0.86 * A**(-1/3)) / FMGEV     # GeV^-1
D_WS = 0.54 / FMGEV                                      # GeV^-1

SIGMA02_MB = {'parent': 20.7, 'bal+sd': 9.08, 'nlobk': 22.8}    # sigma0/2 of the fits [mb]
CONF = {'parent': 'kcbk-map-parent-0.00', 'bal+sd': 'kcbk-map-bal+sd-0.00',    # config name in the result files
        'nlobk': 'nlobk-mv-bal+sd-0.00'}
MB_GEVM2 = 2.56819
N_AMP = 11                          # amplitude columns of read_file (lambda and rel columns are not transformed)
I_QQG = [8, 9, 10]                  # qqg 4D, qqg BK, qqg 5D


def _rho(r):
    return 1 / (np.exp(np.minimum((r - R_WS) / D_WS, 700)) + 1)


_rho0 = 1 / integrate.quad(lambda r: 4 * np.pi * r * r * _rho(r), 0, np.inf)[0]


@np.vectorize
def T_A(b):
    """Woods-Saxon thickness function [GeV^2], int d^2b T_A = 1."""
    return _rho0 * integrate.quad(lambda z: 2 * _rho(np.hypot(z, b)), 0, np.inf)[0]


b_grid = np.linspace(0, 80, 1601)
T_A_grid = T_A(b_grid)


def b_tail_of(fit):
    """Start of the dilute tail (A T_A sigma0/2 = 1) and the F(b) files used, as in b_integral.cpp."""
    b_tail = optimize.brentq(lambda b: A * T_A(b) * SIGMA02_MB[fit] * MB_GEVM2 - 1, 0, 100)
    b_last = 2 * int(b_tail / 2)
    return b_tail, np.arange(0, b_last + 1, 2)


def F_profile(fit):
    """F(b) on b_grid for every W and amplitude column. Returns W, F (b, W, column), table of the Pb file."""
    B_TAIL, B_FILES = b_tail_of(fit)
    W, _, A_Pb = pf.read_file(dir_path_T + f'results-A208-{CONF[fit]}-upsilon-T-Q2_0.01.dat')
    _, _, A_p = pf.read_file(dir_path_T + f'results-{CONF[fit]}-upsilon-T-Q2_0.01.dat')
    F_files = np.array([pf.read_file(dir_path_T + f'Fb/results-Fb-{CONF[fit][:-5]}-b{b}-upsilon-T-Q2_0.01.dat')[2]
                        for b in B_FILES])

    F = np.empty((len(b_grid),) + A_Pb.shape)
    inner = b_grid <= B_FILES[-1]
    tail = b_grid >= B_TAIL
    gap = ~inner & ~tail
    F[inner] = CubicSpline(B_FILES, F_files, axis=0)(b_grid[inner])
    F[tail] = A * T_A_grid[tail][:, None, None] * A_p[None]
    x = (b_grid[gap] - B_FILES[-1]) / (B_TAIL - B_FILES[-1])
    F[gap] = (1 - x)[:, None, None] * F_files[-1][None] + x[:, None, None] * (A * T_A(B_TAIL) * A_p)[None]

    # non-linear (qqg) columns: match the b-integral to the Pb file with a T_A^2-shaped tail correction
    S = integrate.trapezoid(2 * np.pi * b_grid[:, None, None] * F, b_grid, axis=0)
    T2 = integrate.trapezoid(2 * np.pi * b_grid[tail] * T_A_grid[tail]**2, b_grid[tail])
    for c in I_QQG:
        F[tail, :, c] += (A_Pb[:, c] - S[:, c])[None] / T2 * T_A_grid[tail][:, None]**2
    return W, F, A_Pb


def sigma_exact(fit, NLO_scheme='squared', t_max=0.3, n_t=600):
    W, F, A_Pb = F_profile(fit)
    t = np.concatenate([[0], np.geomspace(1e-7, t_max, n_t)])

    def dsdt(Delta):
        w = 2 * np.pi * b_grid * special.j0(b_grid * Delta)
        table = integrate.trapezoid(w[:, None, None] * F[:, :, :N_AMP], b_grid, axis=0)
        table = np.concatenate([table, A_Pb[:, N_AMP:]], axis=1)    # lambda of the Pb amplitude (pheno corr., t independent), rel
        cs = pf.calculate_cross_section(W, table, 'NR wave function', 'T', pf.O_LDME0, pf.q_LDME0,
                                        NLO_scheme=NLO_scheme)
        return cs['LO'], cs['NLO']

    ds = np.array([dsdt(np.sqrt(ti)) for ti in t])      # (t, LO/NLO, W)
    t_min = (M_N * M_V**2 / W**2)**2
    sigma = {}
    for j, order in enumerate(['LO', 'NLO']):
        out = []
        for k in range(len(W)):
            above = t > t_min[k]
            tk = np.concatenate([[t_min[k]], t[above]])
            yk = np.concatenate([[np.interp(t_min[k], t, ds[:, j, k])], ds[above, j, k]])
            out.append(integrate.trapezoid(yk, tk))
        sigma[order] = np.array(out)
    return W, sigma
