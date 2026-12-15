#!/bin/bash

# NATL_ZOOMS_DATA = root of the Zenodo input archive (NAtl_zooms_data/)
DATPATH="${NATL_ZOOMS_DATA}"
RUNIDS="u-dm257 u-dn568 u-ds686"
KEY="dm257_dn568_ds686"
FREQ=1y
OBS_RPD_PRF="${NATL_ZOOMS_DATA}/obs/RAPID/moc_vertical.nc"

echo 'plot RAPID mocz'
python plot_rapid_mocz.py -runid $RUNIDS -dir ${DATPATH} -o ${KEY}_rapid_mocz -st ${FREQ} -p moc_z_RAPID -obs ${OBS_RPD_PRF}

