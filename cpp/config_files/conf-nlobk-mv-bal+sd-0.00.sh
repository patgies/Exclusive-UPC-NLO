#!/bin/sh
# Proton, full NLO BK (double+single log resummed), MV initial condition, Balitsky (LO kernel) +
# smallest-dipole (NLO terms) running coupling, MAP parameters of arXiv:2604.22332 (Table I).
# Dipole from github.com/hejajama/nlobk_dipole_nucleus (nlobk_mv_balsd), 4th header line set to Y0=0 (x0=1).
# Impact factor: same n_f-independent running coupling as the KCBK fit of arXiv:2506.00487 (Sec. II of 2604.22332).
# Same fit as conf-A208-nlobk-mv-bal+sd-0.00.sh, for the ratio sigma_Pb / (A^2 sigma_p).

Y0_if=0.0
Q_0=1.0
m_N=1.0
sigma_0_half_mb=22.8
C2=9.83
lambda_QCD=0.241
c_small=0.2
mu_0=0.6025
dipole_file=data/nlobk_2604.22332/nlobk_mv_balsd/proton.dat
alpha_s_scheme=bal+sd

CONF_STRING="-Y0_if $Y0_if -Q_0 $Q_0 -m_N $m_N -sigma_0_half_mb $sigma_0_half_mb -C2 $C2 -c_small $c_small -lambda_QCD $lambda_QCD -mu_0 $mu_0 -dipole_file $dipole_file -alpha_s_scheme $alpha_s_scheme"
