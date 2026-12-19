#!/bin/sh
# Pb (A=208), LO rcBK MV^e fit, arXiv:1309.6963. x0 = 0.01, 4th header line Y0 = 4.60517.
# LO only: run with -xpom and use LO(Y_pom).

Y0_if=0.0
Q_0=1.0
m_N=1.0
sigma_0_half_mb=16.36
C2=7.2
lambda_QCD=0.241
c_small=0.2
mu_0=0.6025
dipole_file=data/lobk_mve_1309.6963/proton.dat
alpha_s_scheme=bal+sd    # only for the NLO columns
A=208
d_fm=0.54
R_A_plus_fm=1.12
R_A_minus_fm=0.86
b_folder="data/lobk_mve_1309.6963/Pb/Pb_b_%d.dat"

CONF_STRING="-Y0_if $Y0_if -Q_0 $Q_0 -m_N $m_N -sigma_0_half_mb $sigma_0_half_mb -C2 $C2 -c_small $c_small -lambda_QCD $lambda_QCD -mu_0 $mu_0 -dipole_file $dipole_file -alpha_s_scheme $alpha_s_scheme -b_dependent -d_fm $d_fm -R_A_minus_fm $R_A_minus_fm -R_A_plus_fm $R_A_plus_fm -b_folder $b_folder -A $A"
