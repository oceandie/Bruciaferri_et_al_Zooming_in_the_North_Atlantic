#!/bin/bash

DATPATH="/data/users/diego.bruciaferri/done_OK/"
RUNIDS="u-dm257 u-dn568 u-ds686"
KEY="dm257_dn568_ds686"
FREQ=1y
OBS_RPD_PRF=/data/users/nemo/data/observations/ocean/RAPID/MOC_streamfunction_profiles/moc_vertical.nc

echo 'plot RAPID mocz'
python plot_rapid_mocz.py -runid $RUNIDS -dir ${DATPATH} -o ${KEY}_rapid_mocz -st ${FREQ} -p moc_z_RAPID -obs ${OBS_RPD_PRF}

