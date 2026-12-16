#!/bin/bash
# Upsilon amplitudes at accuracy level 4 (4x more points in the 4-dimensional qqg integral, the only noisy term).
# Tasks 0-2 = proton, 3-5 = Pb, for the KCBK parent, KCBK Bal+SD and NLO-BK MV fits.
# Output in output/transverse/acc4/; the level 2 results in output/transverse/ are not touched.
#
# Usage (from cpp/):  sbatch submit_acc4_upsilon.sh
#SBATCH --job-name=ups_acc4
#SBATCH --output=output/transverse/acc4/slurm-%A_%a.out
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=20
#SBATCH --time=3-00:00:00
#SBATCH --partition=normal
#SBATCH --array=0-5

cd "$SLURM_SUBMIT_DIR"
CONFS=(kcbk-map-parent-0.00 kcbk-map-bal+sd-0.00 nlobk-mv-bal+sd-0.00
       A208-kcbk-map-parent-0.00 A208-kcbk-map-bal+sd-0.00 A208-nlobk-mv-bal+sd-0.00)
CONF=${CONFS[$SLURM_ARRAY_TASK_ID]}
source config_files/conf-${CONF}.sh

W=$(python3 evaluation_points.py 50 1000 20)
Q2=$(python3 evaluation_points.py 0.01 0.01 20)

time build/bin/NLO_amplitude -int_points_dim_low 500000 -int_points_dim_4 20000000 -int_points_dim_6 5000000 \
    $CONF_STRING -W $W -Q2 $Q2 -m_q 4.73015 -M_V 9.46030 -thread 20 \
    -ofileT output/transverse/acc4/results-${CONF}-upsilon-T-Q2_0.01.dat
