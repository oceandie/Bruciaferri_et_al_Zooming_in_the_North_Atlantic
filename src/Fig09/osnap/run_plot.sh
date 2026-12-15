#!/bin/bash

# NATL_ZOOMS_DATA = root of the Zenodo input archive (NAtl_zooms_data/)
DATPATH="${NATL_ZOOMS_DATA}"
RUNIDS="u-dm257 u-dn568 u-ds686"
KEY="dm257_dn568_ds686"

# OSNAP West
echo 'plot OSNAP west mocsig'
python plot_osnap_mocsig.py -runid $RUNIDS -dir ${DATPATH} -o ${KEY}_osnap_mocsig_west -st OSNAPwest -p moc_sigma0

# OSNAP East
echo 'plot OSNAP east mocsig'
python plot_osnap_mocsig.py -runid $RUNIDS -dir ${DATPATH} -o ${KEY}_osnap_mocsig_east -st OSNAPeast -p moc_sigma0

