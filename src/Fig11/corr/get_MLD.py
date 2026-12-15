import iris
import glob
from misc_fileio_p3 import picklesave

dirs=glob.glob('/data/users/diego.bruciaferri/done_OK/u*')

dav={}
for d in dirs:
   files=sorted(glob.glob(d+'/LAB_MXL*1m_198[89]*'))+sorted(glob.glob(d+'/LAB_MXL*1m_199*'))+sorted(glob.glob(d+'/LAB_MXL*1m_200*'))+sorted(glob.glob(d+'/LAB_MXL*1m_201[0-7]*'))
   print(d,len(files))
   mld=0.0
   for f in files:
      mld+=iris.load(f)[0][0].data
   mld/=float(len(files))
   dav[d.split('/')[-1]]=mld
 
dav['obs']=457 
dav['err']=215
   
picklesave(dav,'LAB_MXL.pkl')
   
