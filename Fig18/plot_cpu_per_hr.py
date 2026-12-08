import matplotlib.pyplot as plt
import numpy as np

# Values represent the time (in seconds) needed to simulate 1 month. They are the "Elapsed time" 
# read from the job.out of the third month of the simulation.
# [0] = GOSI4      u-ds686 no-AGRIF (run2, NEMO_IPROC=48, NEMO_JPROC=42, NEMO_NPROC=1314)
# [1] = GOSI4.na+  u-ds686 3 zooms (run1, NEMO_IPROC=48, NEMO_JPROC=42, NEMO_NPROC=1314)
# [2] = GOSI12     u-do674 (run1, NEMO_IPROC=108, NEMO_JPROC=95, NEMO_NPROC=6149)
# [3] = GOSI4.G12  u-ds686 1 zoom (run3, NEMO_IPROC=48, NEMO_JPROC=42, NEMO_NPROC=1314)
# [4] = GOSI4.L20  u-dt898 (run1, NEMO_IPROC=48, NEMO_JPROC=42, NEMO_NPROC=1314) 
# [5] = GOSI4.M20   (run1, NEMO_IPROC=48, NEMO_JPROC=42, NEMO_NPROC=1314)

time = np.asarray([364., 2160., 4627., 889.,993.,706.])

# Values represent the number of processors allocated to NEMO
# from NEMO_NPROC variable in rose_suite.conf
nemo_proc = np.asarray([1314, 1314, 6149, 1314, 1314, 1314])
# Values represent the number of processors allocated to XIOS
# from XIOS_NPROC variable in rose_suite.conf
xios_proc = np.asarray([8., 8., 24., 8, 8, 8])

CHSY = (nemo_proc+xios_proc) * (time / (60.*60.)) * 12.

color = ['blue','green','red','cyan','magenta','gold']

x = np.arange(6)
r = plt.bar(x, height=CHSY, color=color)
plt.xticks(x, ['GOSI4','GOSI4.NA+','GOSI12','GOSI4.G12','GOSI4.L20','GOSI4.M20'])
plt.ylabel('Core-hours per simulated year (CHSY)')
plt.bar_label(r, padding=3, fmt='%.2f', fontsize='small')

plt.savefig("cpuhr.png", bbox_inches="tight")
print("done")
plt.close()

