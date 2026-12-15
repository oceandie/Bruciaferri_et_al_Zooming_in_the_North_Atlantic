import iris
import glob
from misc_fileio_p3 import picklesave

dirs=glob.glob('/data/users/diego.bruciaferri/done_OK/u*')

mav={}
for d in dirs:
   files=sorted(glob.glob(d+'/rapid_z/moc_z*1y*'))
   print(d,len(files))
   m=0.0
   for f in files:
      m+=iris.load(f,'Total_max_amoc_rapid')[0][0,0,0].data
   m/=float(len(files))
   mav[d.split('/')[-1]]=m
   
av=iris.load('/data/users/diego.bruciaferri/done_OK/u-dm257/rapid_z/mean_obs_rpd_moc.nc','overturning transport ')[0].data.data
#sd=iris.load('/data/users/diego.bruciaferri/done_OK/u-dm257/rapid_z/std_dev_obs_rpd_moc.nc','overturning transport ')[0].data.data 

mav['obs']=av
mav['err']=0.9
   
picklesave(mav,'rapid_z_max.pkl')
   
