import iris
import glob
from misc_fileio_p3 import picklesave

dirs=glob.glob('/data/users/diego.bruciaferri/done_OK/u*')

sav={}
for d in dirs:
   files=sorted(glob.glob(d+'/SSSav*1y_198[89]*'))+sorted(glob.glob(d+'/SSSav*1y_199*'))+sorted(glob.glob(d+'/SSSav*1y_200*'))+sorted(glob.glob(d+'/SSSav*1y_201[0-7]*'))
   print(d,len(files))
   s=0.0
   for f in files:
      s+=iris.load(f)[0][0].data
   s/=float(len(files))
   sav[d.split('/')[-1]]=s
   
   
#ref = EN4
sav['obs'] = 33.97744108143307
sav['err'] = 0.13480149124388918

picklesave(sav,'SSSav.pkl')
   
