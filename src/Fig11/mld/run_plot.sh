#!/bin/bash

# NATL_ZOOMS_DATA = root of the Zenodo input archive (NAtl_zooms_data/)
# plot_time_series.py globs ${DATPATH}/<runid>/<pattern>: the * below matches the configuration folder
DATPATH="${NATL_ZOOMS_DATA}/simulations/*"
RUNIDS="u-dm257 u-do946 u-dt898 u-do240"
KEY="dm257_do946_dt898_do240"

echo 'plot mean MXL depth in Lab Sea time series'
#python plot_time_series.py -noshow -runid $RUNIDS -f *LAB_MXL*1m*0301*T*003*.nc -var '(somxl030z10)' -title "Mean MXL in Lab Sea in March (m)" -dir ${DATPATH} -o ${KEY}_MXL_LAB_MEAN -sf -1 -obs MXL_lab_mean_obs.txt
python plot_time_series.py -noshow -runid $RUNIDS -f 'diagnostics/mld/*LAB_MXL*1m*0301*T*003*.nc' -var '(somxl030z10)' -dir "${DATPATH}" -o ${KEY}_MXL_LAB_MEAN -sf -1 -obs MXL_lab_mean_obs.txt
