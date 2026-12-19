"""
Proton check for the Upsilon(1S) Pb predictions: sigma(gamma p -> Upsilon p) vs W with the KCBK MAP fits
(arXiv:2506.00487) and the NLO-BK MV Bal+SD fit (arXiv:2604.22332), compared with HERA and LHC data.
NLO with and without the phenomenological corrections (skewness and real part).
(LO values are still printed, to show the size of the NLO correction.)

    sigma = dsigma/dt(t=0) / B,   B = b_0 = 4.3 GeV^-2 for Upsilon (see plotting_functions.initialize)
"""
import os
import numpy as np
import matplotlib.pyplot as plt

import plot_style
import plotting_functions
import experimental_data

plotting_functions.particle = 'upsilon'
plotting_functions.initialize()

reg_scheme = 'NR wave function'
dir_path_T = os.path.dirname(os.path.realpath(__file__)) + r'/../cpp/output/transverse/'
# Proton and b-integrated Pb results at accuracy level 4 (4x points in the 4D qqg integral, less Monte Carlo noise)
results_dir = dir_path_T + 'acc4/'
fig_path = os.path.dirname(os.path.realpath(__file__)) + r'/../figures/'
LEG_FS = 16          # legend font size (was 14)
LEG_SPACING = 0.4   # vertical space between legend rows (matplotlib default 0.5)

fits = {
    'parent': {'label': r'KCBK parent dipole', 'color': plot_style.RED,  'conf': 'kcbk-map-parent-0.00'},
    'bal+sd': {'label': r'KCBK Bal+SD',        'color': plot_style.BLUE, 'conf': 'kcbk-map-bal+sd-0.00'},
    'nlobk':  {'label': r'NLO-BK MV Bal+SD',   'color': '#1b7837',       'conf': 'nlobk-mv-bal+sd-0.00'},
    # LO rcBK MV^e (arXiv:1309.6963), LO only: LO at x_P, 'decay width' normalisation (as in Jani's plot_LO_choice.py),
    # from cpp/run_LO_upsilon.sh. Evolution starts at x0 = 0.01, so only W >= 95 GeV (x_P < x0) is plotted.
    'lo':     {'label': r'LO rcBK MV$^e$',     'color': 'k',             'conf': 'LOBK-MVe', 'LO': True,
               'dir': dir_path_T + 'LO/', 'W_min': 95},
}

data = [
    (r'H1 (2000)',      experimental_data.sigma_tot_Upsilon_H1(),      'v'),
    (r'ZEUS (1998)',    experimental_data.sigma_tot_Upsilon_ZEUS_v1(), 'o'),
    (r'ZEUS (2009)',    experimental_data.sigma_tot_Upsilon_ZEUS_v2(), 's'),
    (r'CMS pPb (2019)', experimental_data.sigma_tot_Upsilon_CMS(),     'D'),
    (r'LHCb (2015)',    experimental_data.sigma_tot_Upsilon_LHCb(),    '^'),
]


def sigma_p(fit, pheno):
    plotting_functions.pheno_correction = pheno
    file_p = fits[fit].get('dir', results_dir) + 'results-' + fits[fit]['conf'] + '-upsilon-T-Q2_0.01.dat'
    if fits[fit].get('LO'):     # LO fit: LO(Y_pom) only, returned as both LO and the plotted cross section
        cs = plotting_functions.get_cross_section_values(file_p, 'decay width', "T", NLO_scheme='squared')
        lo = main = cs[6]
    else:
        cs = plotting_functions.get_cross_section_values(file_p, reg_scheme, "T", NLO_scheme='squared')
        lo, main = cs[2], cs[3]
    W = cs[0]
    C_int = plotting_functions.t_integration_coefficient(W)
    main = np.where(W >= fits[fit].get('W_min', 0), main, np.nan)
    return W, C_int * lo, C_int * main     # W, LO, plotted (NLO; LO for the LO fit)  [nb]


print('sigma(gamma p -> Upsilon p) [nb]:')
for fit in fits:
    for pheno in [False, True]:
        W, lo, nlo = sigma_p(fit, pheno)
        i = [np.argmin(np.abs(W - w)) for w in [100, 200, 500, 1000]]
        print(f'  {fit:7s} pheno={str(pheno):5s}  W = ' + '  '.join(f'{W[j]:.0f}: LO {lo[j]:.3f} NLO {nlo[j]:.3f}' for j in i))
    print(f'  {fit:7s} NLO/LO (no pheno) = ' + '  '.join(f'{W[j]:.0f}: {nlo[j]/lo[j]:.2f}' for j in i))

# Color = fit; line style: solid without, dashed with pheno. corr. (NLO; LO for the LO fit)
fig = plt.figure(figsize=plot_style.FIGSIZE)
for fit, style in fits.items():
    W, lo, nlo = sigma_p(fit, False)
    plt.plot(W, nlo, '-', color=style['color'], linewidth=2.5)
    W, lo, nlo = sigma_p(fit, True)
    plt.plot(W, nlo, '--', color=style['color'], linewidth=2)

for label, (x, y), marker in data:
    if len(y) == 5:     # [value, stat-, syst-, stat+, syst+], W bins given
        xerr = [x[0] - x[1], x[2] - x[0]]
        yerr = [np.sqrt(y[1]**2 + y[2]**2), np.sqrt(y[3]**2 + y[4]**2)]
    else:               # [value, err-, err+] (LHCb), no W bins
        xerr = None
        yerr = [y[1], y[2]]
    plt.errorbar(x[0], y[0], xerr=xerr, yerr=yerr, fmt=marker, color='k', markersize=7, capsize=3,
                 elinewidth=1.2, linestyle='none', label=label)

ax = plt.gca()
plt.xscale('log')
plt.yscale('log')
plt.xlim([30, 3000])
plt.xlabel(r'$W$ [GeV]', labelpad=15)
plt.ylabel(r'$\sigma(\gamma p \rightarrow \Upsilon(1S)\, p)$ [nb]', labelpad=10)
plt.ylim([1e-2, 10])
# Three legends: fits (color), line styles (black), data
fit_handles = [plt.Line2D([], [], color=style['color'], linewidth=3) for style in fits.values()]
fit_legend = plt.legend(fit_handles, [style['label'] for style in fits.values()], frameon=False,
                        fontsize=LEG_FS, labelspacing=LEG_SPACING, loc='upper left')
ax.add_artist(fit_legend)
style_handles = [plt.Line2D([], [], color='k', linestyle=ls, linewidth=2.5) for ls in ['--']]
style_legend = plt.legend(style_handles, [r'pheno corrections'], frameon=False,
                          fontsize=LEG_FS, labelspacing=LEG_SPACING, loc='upper left', bbox_to_anchor=(0.0, 0.775))    # under the fit legend
ax.add_artist(style_legend)
plt.legend(frameon=False, fontsize=LEG_FS, labelspacing=LEG_SPACING, loc='lower right')
plt.tight_layout()
fig.savefig(fig_path + 'upsilon_proton_check.pdf', bbox_inches='tight')
