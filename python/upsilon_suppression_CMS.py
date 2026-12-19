"""
Nuclear suppression of coherent Upsilon(1S) photoproduction off Pb, compared with CMS
(arXiv:2604.05814, HEPData ins3140573).

    R_g = sqrt( sigma_Pb / sigma_IA ), t-integrated as in CMS (figure, NLO), with
    sigma_IA = A^2 dsigma_p/dt(t=0) * int d|t| |F_Pb(t)|^2 from our own proton.
    The t = 0 ratio sqrt(R) = sqrt( sigma_Pb(t=0) / (A^2 sigma_p(t=0)) ) is only printed.

Dipoles: KCBK MAP fits of arXiv:2506.00487 (parent dipole and Bal+SD) and the NLO-BK MV Bal+SD fit of
arXiv:2604.22332, Q^2 = 0.01, transverse. Pb: dilute tail (scaled proton) from the b where A T_A sigma0/2 = 1.
"""
import os
import sys
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

import plot_style
import plotting_functions
import experimental_data
import upsilon_sigma_exact

plotting_functions.particle = 'upsilon'
# Phenomenological corrections (real part and skewness), as in the proton check. Each cross section uses
# the energy slope lambda of its own amplitude (Pb or proton), so they do not cancel exactly in sqrt(R).
# Also used by the exact t integral (upsilon_sigma_exact.py), with lambda of the b-integrated Pb amplitude.
# Run with --no-pheno to switch them off; those figures are saved with the suffix _nopheno.
PHENO = '--no-pheno' not in sys.argv
FIG_SUFFIX = '' if PHENO else '_nopheno'
plotting_functions.pheno_correction = PHENO
plotting_functions.initialize()

A = 208
W_CMS = 217.92
reg_scheme = 'NR wave function'

dir_path_T = os.path.dirname(os.path.realpath(__file__)) + r'/../cpp/output/transverse/'
# Proton and b-integrated Pb results at accuracy level 4 (4x points in the 4D qqg integral, less Monte Carlo noise)
results_dir = dir_path_T + 'acc4/'
fig_path = os.path.dirname(os.path.realpath(__file__)) + r'/../figures/'
LEG_FS = 18          # legend font size (was 16)
LEG_SPACING = 0.4   # vertical space between legend rows (matplotlib default 0.5)

# 'conf': config name of the result files; 'exact': F(b) runs exist for the exact t integral.
# 'order', 'reg': the cross section used (key of calculate_cross_section) and the wave-function normalisation;
# 'dir': folder of the proton and b-integrated Pb results.
# LO fit: LO rcBK MV^e dipoles (arXiv:1309.6963), run with -xpom (cpp/run_LO_upsilon.sh). As in Jani's
# plot_LO_choice.py: LO(Y_pom) = LO at x_P = (M_V^2 + Q^2)/(W^2 + Q^2), 'decay width' normalisation.
NLO = {'order': 'NLO', 'reg': 'NR wave function', 'dir': results_dir}
fits = {
    'parent': {'label': r'KCBK parent dipole', 'color': plot_style.RED,  'conf': 'kcbk-map-parent-0.00',  'exact': True, **NLO},
    'bal+sd': {'label': r'KCBK Bal+SD',        'color': plot_style.BLUE, 'conf': 'kcbk-map-bal+sd-0.00',  'exact': True, **NLO},
    'nlobk':  {'label': r'NLO-BK MV Bal+SD',   'color': '#1b7837',       'conf': 'nlobk-mv-bal+sd-0.00',  'exact': os.path.exists(dir_path_T + 'Fb/results-Fb-nlobk-mv-bal+sd-b32-upsilon-T-Q2_0.01.dat'), **NLO},
    'lo':     {'label': r'LO rcBK MV$^e$',     'color': 'k',             'conf': 'LOBK-MVe',
               'exact': True, 'order': 'LO_pom', 'reg': 'decay width', 'dir': dir_path_T + 'LO/',
               # evolution starts at x0 = 0.01: for W < 95 GeV, x_P > x0 and the code uses the frozen initial
               # condition (no W dependence, lambda = 0) -> not plotted there
               'W_min': 95},
}
if not os.path.exists(dir_path_T + 'LO/Fb/results-Fb-LOBK-MVe-b32-upsilon-T-Q2_0.01.dat'):    # LO run not finished
    del fits['lo']


def result_file(fit, nucleus=''):
    return fits[fit]['dir'] + 'results-' + nucleus + fits[fit]['conf'] + '-upsilon-T-Q2_0.01.dat'


# The 4-dimensional qqg integral (column "qqg 4D no BK") has ~0.2-0.4% Monte Carlo noise from point to
# point in W; all other terms are smooth. If SMOOTH, that one term is replaced by a cubic fit in ln W.
SMOOTH = False
I_QQG_4D = 8    # its index in the amplitude table returned by read_file
SMOOTH_DEGREE = 3


def cross_sections(file, NLO_scheme, smooth, reg=reg_scheme):
    W, Q2, table = plotting_functions.read_file(file)
    if smooth:
        lnW = np.log(W)
        table[:, I_QQG_4D] = np.polyval(np.polyfit(lnW, table[:, I_QQG_4D], SMOOTH_DEGREE), lnW)
    cs = plotting_functions.calculate_cross_section(np.sqrt(Q2), table, reg, "T",
                                                    O_LDME=plotting_functions.O_LDME0,
                                                    q_LDME=plotting_functions.q_LDME0, NLO_scheme=NLO_scheme)
    return W, cs


def sqrt_R(fit, NLO_scheme, order, smooth=SMOOTH):
    """sqrt(sigma_Pb / (A^2 sigma_p)) vs W, order = 'LO' or 'NLO'.
    No relativistic corrections for Upsilon. Use NLO_scheme='squared': with the parent-dipole fit the
    NLO correction is large and negative, so the linearized scheme 'LO(Ydip)' gives sigma < 0."""
    file_p = result_file(fit)
    file_A = result_file(fit, 'A208-')
    if fits[fit]['order'] != 'NLO':     # LO fit: only its own LO
        order = fits[fit]['order']
    W, cs_p = cross_sections(file_p, NLO_scheme, smooth, fits[fit]['reg'])
    _, cs_A = cross_sections(file_A, NLO_scheme, smooth, fits[fit]['reg'])
    return W, np.sqrt(cs_A[order] / (A**2 * cs_p[order]))


def plotted(fit, W, y):
    """y with nan where the fit is not used (below its W_min)."""
    return np.where(W >= fits[fit].get('W_min', 0), y, np.nan)


def at_W_CMS(W, y):
    return np.interp(np.log(W_CMS), np.log(W), y)


# Numbers at the CMS point
print(f'sqrt(R) at t = 0, W = {W_CMS} GeV:')
for fit in fits:
    W, lo = sqrt_R(fit, 'squared', 'LO')
    _, nlo = sqrt_R(fit, 'squared', 'NLO')
    _, nlo_raw = sqrt_R(fit, 'squared', 'NLO', smooth=False)
    print(f'  {fit:7s}  LO {at_W_CMS(W, lo):.3f}   NLO {at_W_CMS(W, nlo):.3f}'
          f'   (unsmoothed {at_W_CMS(W, nlo_raw):.3f}, max |smoothed - unsmoothed| = {np.max(np.abs(nlo - nlo_raw)):.3f})')

W_d, Rg = experimental_data.Rg_Upsilon_Pb_CMS()
print(f'  CMS      R_g = {Rg[0][0]} +- {Rg[1][0]} (stat) +- {Rg[2][0]} (syst)')


# ---------------------------------------------------------------------------------------------
# sigma(gamma Pb -> Upsilon Pb) vs W, as in Fig. 3 of the CMS paper:
#     sigma(W) = dsigma/dt(t=0) * Phi(t_min),   Phi(t_min) = int_{|t_min|}^inf d|t| |F_Pb(t)|^2
# F_Pb: Woods-Saxon form factor (same R_A, d as the dipole initial condition), F(0) = 1.
# |t_min| = (m_N x)^2 with x = M_V^2 / W^2 at Q^2 = 0; it suppresses the cross section at low W.
# ---------------------------------------------------------------------------------------------
FMGEV = 0.1973269804
M_N = 0.938
M_V = 9.46030
R_WS = (1.12 * A**(1/3) - 0.86 * A**(-1/3)) / FMGEV     # GeV^-1
D_WS = 0.54 / FMGEV                                      # GeV^-1

r = np.linspace(0, R_WS + 20*D_WS, 4000)
rho_r2 = r**2 / (1 + np.exp((r - R_WS) / D_WS))


def form_factor(q):
    return np.array([np.trapz(rho_r2 * np.sinc(qi * r / np.pi), r) for qi in np.atleast_1d(q)]) / np.trapz(rho_r2, r)


t_grid = np.linspace(0, 0.2, 20001)                      # |t| [GeV^2]; |F|^2 is negligible beyond
F2 = form_factor(np.sqrt(t_grid))**2
Phi_cumulative = np.concatenate([[0], np.cumsum((F2[1:] + F2[:-1]) / 2 * np.diff(t_grid))])
Phi_total = Phi_cumulative[-1]


def Phi(W):
    t_min = (M_N * M_V**2 / W**2)**2
    return Phi_total - np.interp(t_min, t_grid, Phi_cumulative)


def sigma_gammaPb(fit, order):
    if fits[fit]['order'] != 'NLO':
        order = fits[fit]['order']
    W, cs_A = cross_sections(result_file(fit, 'A208-'), 'squared', SMOOTH, fits[fit]['reg'])
    return W, cs_A[order] * Phi(W)    # nb/GeV^2 * GeV^2 = nb


def sigma_IA_own(fit):
    """Impulse approximation with our own proton: A^2 dsigma_p/dt(t=0) * Phi."""
    W, cs_p = cross_sections(result_file(fit), 'squared', SMOOTH, fits[fit]['reg'])
    return W, A**2 * cs_p[fits[fit]['order']] * Phi(W)


# Exact t integral from the amplitude at fixed b, F(b) (see upsilon_sigma_exact.py)
# ds[:, 1, :] = the fit's own order (NLO, or LO for the LO fit)
dsdt_exact = {fit: upsilon_sigma_exact.dsigma_dt(fit, reg_scheme=fits[fit]['reg'],
                                                orders=('LO', 'NLO') if fits[fit]['order'] == 'NLO' else (fits[fit]['order'],) * 2)
              for fit in fits if fits[fit]['exact']}    # W, t, ds
sigma_exact = {fit: (W_e, upsilon_sigma_exact.sigma_from_dsdt(W_e, t_e, ds_e)) for fit, (W_e, t_e, ds_e) in dsdt_exact.items()}

W_s, sig = experimental_data.sigma_gammaPb_Upsilon_CMS()
print(f'\nsigma(gamma Pb -> Upsilon Pb) at W = {W_CMS} GeV [nb]:')
for fit in fits:
    W, s_lo = sigma_gammaPb(fit, 'LO')
    _, s_nlo = sigma_gammaPb(fit, 'NLO')
    _, s_ia = sigma_IA_own(fit)
    exact = '   exact:    -         -   '
    if fit in sigma_exact:
        W_e, s_e = sigma_exact[fit]
        exact = f'   exact: LO {at_W_CMS(W_e, s_e["LO"]):6.1f}   NLO {at_W_CMS(W_e, s_e["NLO"]):6.1f}'
    print(f'  {fit:7s}  form factor: LO {at_W_CMS(W, s_lo):6.1f}   NLO {at_W_CMS(W, s_nlo):6.1f}' + exact +
          f'   (IA with own proton, NLO: {at_W_CMS(W, s_ia):6.1f})')
print(f'  CMS      {sig[0][0]} +- {sig[1][0]} (stat) +- {sig[2][0]} (syst)')

def Rg_integrated(fit):
    """R_g = sqrt(sigma_Pb / sigma_IA) as defined by CMS, at the fit's order (NLO, or LO for the LO fit): exact t-integrated sigma_Pb over the impulse
    approximation A^2 dsigma_p/dt(t=0) * Phi(t_min) with our own proton."""
    W, s_e = sigma_exact[fit]
    _, s_ia = sigma_IA_own(fit)
    return W, np.sqrt(s_e['NLO'] / s_ia)


print(f'\nt-integrated R_g = sqrt(sigma_Pb / sigma_IA) (NLO; LO for the LO fit), at W = {W_CMS} GeV:')
for fit in sigma_exact:
    print(f'  {fit:7s}  {at_W_CMS(*Rg_integrated(fit)):.3f}')


# Figure: R_g = sqrt(sigma_Pb / sigma_IA) vs W, t-integrated as in CMS (NLO fits at NLO, LO fit at LO)
fig = plt.figure(figsize=plot_style.FIGSIZE)
for fit, style in fits.items():
    if fit not in sigma_exact:
        continue
    W, Rg_th = Rg_integrated(fit)
    plt.plot(W, plotted(fit, W, Rg_th), '-', color=style['color'], linewidth=2.5, label=style['label'])

err_tot = np.sqrt(Rg[1]**2 + Rg[2]**2)
plt.errorbar(W_d[0], Rg[0], yerr=err_tot, fmt='o', color='k', markersize=8, capsize=4, elinewidth=1.5,
             label=r'CMS $R_g^{\rm Pb}$')

ax = plt.gca()
plt.xscale('log')
plt.xlim([50, 1000])    # the calculation starts at W = 50 GeV
plt.xticks([50, 100, 200, 500, 1000], ['50', '100', '200', '500', '1000'])
plt.ylim([0, 1])     # linear: the curves and the CMS point are all between 0.4 and 0.9
ax.yaxis.set_major_formatter(plt.FormatStrFormatter('%g'))    # 0, 0.2, ..., 1 (no trailing zeros)
ax.tick_params(axis='y', which='major', pad=8)    # numbers slightly further from the axis (default 3.5)
plt.xlabel(r'$W_{\gamma N}$ [GeV]', labelpad=15)
plt.ylabel(r'$\sqrt{\sigma_{\rm Pb}/\sigma_{\rm IA}}$', labelpad=10)
ax.text(0.95, 0.97, r'$\gamma\,{\rm Pb} \rightarrow \Upsilon(1S)\,{\rm Pb}$', transform=ax.transAxes,
        ha='right', va='top', fontsize=plot_style.LABEL_FONTSIZE)
if PHENO:    # label only on the plots with pheno corrections
    ax.text(0.95, 0.885, 'Pheno corrections = True', transform=ax.transAxes,
            ha='right', va='top', fontsize=plot_style.LEGEND_FONTSIZE - 4)
plt.legend(frameon=False, fontsize=LEG_FS, labelspacing=LEG_SPACING, loc='lower left')    # curves are high at low W
plt.tight_layout()
fig.savefig(fig_path + f'upsilon_suppression_CMS_Pb{FIG_SUFFIX}.pdf', bbox_inches='tight')


# Solid: exact t integral; dashed: form-factor approximation. Both NLO.
# (No F(b) runs for NLO-BK yet: form-factor approximation only.)
fig2 = plt.figure(figsize=plot_style.FIGSIZE)
for fit, style in fits.items():
    W, s_ff = sigma_gammaPb(fit, 'NLO')
    if fit in sigma_exact:
        W_e, s_e = sigma_exact[fit]
        plt.plot(W_e, plotted(fit, W_e, s_e['NLO']), '-', color=style['color'], linewidth=2.5, label=style['label'])
        plt.plot(W, plotted(fit, W, s_ff), '--', color=style['color'], linewidth=2)
    else:
        plt.plot(W, s_ff, '--', color=style['color'], linewidth=2, label=style['label'] + ' (form factor)')
plt.plot([], [], '--', color='k', linewidth=2, label=r'form-factor approx.')    # one legend entry for all dashed lines

plt.errorbar(W_s[0], sig[0], yerr=np.sqrt(sig[1]**2 + sig[2]**2), fmt='o', color='k', markersize=8,
             capsize=4, elinewidth=1.5, label=r'CMS ($|y| < 0.2$)')
ax = plt.gca()
plt.xscale('log')
plt.xlim([50, 1000])    # the calculation starts at W = 50 GeV
plt.xticks([50, 100, 200, 500, 1000], ['50', '100', '200', '500', '1000'])
plt.yscale('log')
plt.ylim([1, 1e3])
plt.xlabel(r'$W_{\gamma N}$ [GeV]', labelpad=15)
plt.ylabel(r'$\sigma(\gamma\,{\rm Pb} \rightarrow \Upsilon(1S)\,{\rm Pb})$ [nb]', labelpad=10)
if PHENO:
    ax.text(0.05, 0.95, 'Pheno corrections = True', transform=ax.transAxes,
            ha='left', va='top', fontsize=plot_style.LEGEND_FONTSIZE - 4)
plt.legend(frameon=False, fontsize=LEG_FS, labelspacing=LEG_SPACING, loc='lower right')
plt.tight_layout()
fig2.savefig(fig_path + f'upsilon_sigma_gammaPb_CMS{FIG_SUFFIX}.pdf', bbox_inches='tight')


# ---------------------------------------------------------------------------------------------
# dsigma/dt(gamma Pb -> Upsilon Pb) vs |t| at W_CMS, NLO
# Solid: exact (Fourier transform of F(b)); dashed: form-factor approx., dsigma/dt(t=0) |F_Pb(t)|^2.
# ---------------------------------------------------------------------------------------------
t_plot = np.linspace(0, 0.1, 1001)
F2_plot = form_factor(np.sqrt(t_plot))**2

fig3 = plt.figure(figsize=plot_style.FIGSIZE)
for fit, style in fits.items():
    if fit in dsdt_exact:
        W_e, t_e, ds_e = dsdt_exact[fit]
        ds_NLO = np.array([at_W_CMS(W_e, ds_e[i, 1, :]) for i in range(len(t_e))])
        plt.plot(t_e, ds_NLO, '-', color=style['color'], linewidth=2.5)
    W, cs_A = cross_sections(result_file(fit, 'A208-'), 'squared', SMOOTH, fits[fit]['reg'])
    plt.plot(t_plot, at_W_CMS(W, cs_A[fits[fit]['order']]) * F2_plot, '--', color=style['color'], linewidth=1.5)

ax = plt.gca()
plt.xlim([0, 0.1])
ax.xaxis.set_major_formatter(plt.FormatStrFormatter('%g'))    # 0, 0.02, ..., 0.1 (no trailing zeros)
plt.yscale('log')
plt.ylim([1e-2, 1e10])    # room above the curves for the legends
ax.yaxis.set_minor_locator(plt.LogLocator(base=10, subs=np.arange(1, 10), numticks=100))    # minor ticks in every decade (matplotlib drops them for wide ranges)
ax.yaxis.set_minor_formatter(plt.NullFormatter())
plt.xlabel(r'$|t|$ [GeV$^2$]', labelpad=15)
plt.ylabel(r'${\rm d}\sigma/{\rm d}t(\gamma\,{\rm Pb} \rightarrow \Upsilon(1S)\,{\rm Pb})$ [nb/GeV$^2$]', labelpad=10)
ax.text(0.95, 0.95, r'$W_{\gamma N} = 218$ GeV', transform=ax.transAxes, ha='right', va='top', fontsize=LEG_FS + 3)
if PHENO:
    ax.text(0.04, 0.885, 'Pheno corrections = True', transform=ax.transAxes, ha='left', va='top',
            fontsize=plot_style.LEGEND_FONTSIZE - 4)
# Two legends: colors (fits) and line styles
legend_fits = plt.legend([Line2D([0], [0], color=style['color'], linewidth=2.5) for style in fits.values()],
                         [style['label'] for style in fits.values()], frameon=False,
                         fontsize=LEG_FS, labelspacing=LEG_SPACING, loc='upper left', bbox_to_anchor=(0.0, 1.0))
ax.add_artist(legend_fits)
plt.legend([Line2D([0], [0], color='k', linestyle='--', linewidth=1.5)],
           [r'form-factor approx.'], frameon=False, fontsize=LEG_FS, labelspacing=LEG_SPACING,
           loc='upper left', bbox_to_anchor=(0.0, 0.735))    # under the fit legend
plt.tight_layout()
if not PHENO:    # only without pheno corrections (with them: the same curves shifted up by a constant factor)
    fig3.savefig(fig_path + 'upsilon_dsigma_dt_Pb_nopheno.pdf', bbox_inches='tight')
