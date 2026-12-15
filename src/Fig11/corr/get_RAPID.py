import iris
import glob
from misc_fileio_p3 import picklesave
import os
ROOT = os.environ["NATL_ZOOMS_DATA"]  # root of the Zenodo input archive (NAtl_zooms_data/)

dirs=glob.glob(ROOT+'/simulations/*/u-*')   # one folder per suite: simulations/<configuration>/<suite>

mav={}
for d in dirs:
   files=sorted(glob.glob(d+'/diagnostics/rapid_z/moc_z*1y*'))
   if not files: continue   # suites in the archive without these diagnostics
   print(d,len(files))
   m=0.0
   for f in files:
      m+=iris.load(f,'Total_max_amoc_rapid')[0][0,0,0].data
   m/=float(len(files))
   mav[d.split('/')[-1]]=m
   
av=iris.load(ROOT+'/obs/RAPID/mean_obs_rpd_moc.nc','overturning transport ')[0].data.data
#sd=iris.load('/data/users/diego.bruciaferri/done_OK/u-dm257/rapid_z/std_dev_obs_rpd_moc.nc','overturning transport ')[0].data.data 

mav['obs']=av
mav['err']=0.9
   
picklesave(mav,'rapid_z_max.pkl')
   
