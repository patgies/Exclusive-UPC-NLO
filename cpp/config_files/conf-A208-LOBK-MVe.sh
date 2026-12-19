#!/bin/sh
# Pb (A=208), LO rcBK fit MV^e of Lappi and Mantysaari, arXiv:1309.6963 (same proton fit as conf-LOBK-MVe.sh):
# Qs0^2 = 0.06 GeV^2, gamma = 1, e_c = 18.9, C^2 = 7.2, Balitsky running coupling, sigma0/2 = 16.36 mb, x0 = 0.01.
# Pb dipoles: optical Glauber initial condition evolved at each b (b = 0, 2, ..., 32 GeV^-1), copied from
# the D0 project (data/Pb/mve/glauber_mve_<b>); 4th header line set to Y0 = ln(1/x0) = 4.60517.
# For LO calculations: run with -xpom and use the LO(Y_pom) column (as for conf-LOBK-MVe.sh).

Y0_if=0.0
Q_0=1.0
m_N=1.0
sigma_0_half_mb=16.36
C2=7.2
lambda_QCD=0.241
c_small=0.2
mu_0=0.6025
dipole_file=data/lobk_mve_1309.6963/proton.dat
alpha_s_scheme=bal+sd    # required by the code; enters only the NLO columns, not LO(Y_pom)
A=208
d_fm=0.54
R_A_plus_fm=1.12
R_A_minus_fm=0.86
b_folder="data/lobk_mve_1309.6963/Pb/Pb_b_%d.dat"

CONF_STRING="-Y0_if $Y0_if -Q_0 $Q_0 -m_N $m_N -sigma_0_half_mb $sigma_0_half_mb -C2 $C2 -c_small $c_small -lambda_QCD $lambda_QCD -mu_0 $mu_0 -dipole_file $dipole_file -alpha_s_scheme $alpha_s_scheme -b_dependent -d_fm $d_fm -R_A_minus_fm $R_A_minus_fm -R_A_plus_fm $R_A_plus_fm -b_folder $b_folder -A $A"
