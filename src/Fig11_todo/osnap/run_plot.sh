#!/bin/bash

DATPATH="/data/users/diego.bruciaferri/done_OK/"
RUNIDS="u-do946 u-dt898 u-do240"
KEY="do946_dt898_do240"

# OSNAP West
echo 'plot OSNAP west mocsig'
python plot_osnap_mocsig.py -runid $RUNIDS -dir ${DATPATH} -o ${KEY}_osnap_mocsig_west -st OSNAPwest -p moc_sigma0

# OSNAP East
echo 'plot OSNAP east mocsig'
python plot_osnap_mocsig.py -runid $RUNIDS -dir ${DATPATH} -o ${KEY}_osnap_mocsig_east -st OSNAPeast -p moc_sigma0

