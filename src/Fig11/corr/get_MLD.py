import iris
import glob
from misc_fileio_p3 import picklesave
import os
ROOT = os.environ["NATL_ZOOMS_DATA"]  # root of the Zenodo input archive (NAtl_zooms_data/)

dirs=glob.glob(ROOT+'/simulations/*/u-*')   # one folder per suite: simulations/<configuration>/<suite>

dav={}
for d in dirs:
   files=sorted(glob.glob(d+'/diagnostics/mld/LAB_MXL*1m_198[89]*'))+sorted(glob.glob(d+'/diagnostics/mld/LAB_MXL*1m_199*'))+sorted(glob.glob(d+'/diagnostics/mld/LAB_MXL*1m_200*'))+sorted(glob.glob(d+'/diagnostics/mld/LAB_MXL*1m_201[0-7]*'))
   if not files: continue   # suites in the archive without these diagnostics
   print(d,len(files))
   mld=0.0
   for f in files:
      mld+=iris.load(f)[0][0].data
   mld/=float(len(files))
   dav[d.split('/')[-1]]=mld
 
dav['obs']=457 
dav['err']=215
   
picklesave(dav,'LAB_MXL.pkl')
   
