#!/bin/bash
# LO Upsilon amplitudes with the LO rcBK MV^e dipoles (arXiv:1309.6963), proton and Pb, plus F(b) at fixed b
# for the exact t integral. LO only: run with -xpom and use the LO(Y_pom) column; the NLO columns are
# computed with very few points (1000) and must not be used.
# Runs locally (about 30 min on 10 threads). Usage (from cpp/): ./run_LO_upsilon.sh
set -e
cd "$(dirname "$0")"
OUT=output/transverse/LO
mkdir -p $OUT/Fb
W=$(python3 evaluation_points.py 50 1000 20)
Q2=$(python3 evaluation_points.py 0.01 0.01 20)
PTS="-int_points_dim_low 500000 -int_points_dim_4 1000 -int_points_dim_6 1000"
COMMON="-xpom -W $W -Q2 $Q2 -m_q 4.73015 -M_V 9.46030 -thread 10"

for CONF in LOBK-MVe A208-LOBK-MVe; do
    source config_files/conf-${CONF}.sh
    [ -z "$alpha_s_scheme" ] && CONF_STRING="$CONF_STRING -alpha_s_scheme bal+sd"   # conf-LOBK-MVe.sh predates this option
    echo "== $CONF $(date +%T)"
    build/bin/NLO_amplitude $PTS $CONF_STRING $COMMON -ofileT $OUT/results-${CONF}-upsilon-T-Q2_0.01.dat 2>/dev/null
    unset alpha_s_scheme
done

# F(b): proton mode with the Pb dipole at one b and sigma0/2 = 1 GeV^-2 (sigma_0_half_mb = 0.389378)
source config_files/conf-LOBK-MVe.sh
for b in $(seq 0 2 32); do
    echo "== F(b), b = $b $(date +%T)"
    build/bin/NLO_amplitude $PTS -Y0_if $Y0_if -Q_0 $Q_0 -m_N $m_N -sigma_0_half_mb 0.389378 -C2 $C2 -c_small $c_small \
        -lambda_QCD $lambda_QCD -mu_0 $mu_0 -dipole_file data/lobk_mve_1309.6963/Pb/Pb_b_${b}.dat -alpha_s_scheme bal+sd \
        $COMMON -ofileT $OUT/Fb/results-Fb-LOBK-MVe-b${b}-upsilon-T-Q2_0.01.dat 2>/dev/null
done
echo "== done $(date +%T)"
