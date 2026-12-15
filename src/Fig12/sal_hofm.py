import iris
import numpy as np
import matplotlib.pyplot as plt
import glob
from misc_fileio_p3 import pickleread

meshf = '/data/users/diego.bruciaferri/Model_Config/GOSI/GOSI10_input_files/p3.0/mesh_mask_MEs_novf_4env_2930_r12_r16-r075-r040-r035_it2-r030.nc'
dx=iris.load(meshf,'e1t')[0][:,900:1000,900:1000]
dy=iris.load(meshf,'e2t')[0][:,900:1000,900:1000]
dz=iris.load(meshf,'e3t_0')[0][0,:,900:1000,900:1000]
vol=dx.data*dy.data*dz.data

files = sorted(glob.glob('/home/users/laura.jackson/scratch/Nested/GOSI4/*1y*T.nc'))

t=[]
S=[]
ST=[]
for f in files:
   t.append(int(f.split('_')[3][:4]))
   c=iris.load(f,'so_abs')[0][0][:,900:1000,900:1000]
   top = (c.data*vol).sum(axis=2).sum(axis=1)
   bot = (~c.data.mask*vol).sum(axis=2).sum(axis=1)
   S.append(top/bot)
   ST.append(top.sum()/bot.sum())    
   
S=np.array(S)
picklesave({'t':t,'S':S},'S4.pkl')

   
files = sorted(glob.glob('/home/users/laura.jackson/scratch/Nested/L20/nemo_d*1y*T.nc'))

tl=[]
Sl=[]
STl=[]
for f in files:
   tl.append(int(f.split('_')[3][:4]))
   c=iris.load(f,'so_abs')[0][0][:,900:1000,900:1000]
   top = (c.data*vol).sum(axis=2).sum(axis=1)
   bot = (~c.data.mask*vol).sum(axis=2).sum(axis=1)
   Sl.append(top/bot)
   STl.append(top.sum()/bot.sum())
 

Sl=np.array(Sl) 
picklesave({'t':tl,'S':Sl},'Sl.pkl')
 
files = sorted(glob.glob('/home/users/laura.jackson/scratch/Nested/G12/nemo_d*1y*T.nc'))

tg=[]
Sg=[]
STg=[]
for f in files:
   tg.append(int(f.split('_')[3][:4]))
   c=iris.load(f,'so_abs')[0][0][:,900:1000,900:1000]
   top = (c.data*vol).sum(axis=2).sum(axis=1)
   bot = (~c.data.mask*vol).sum(axis=2).sum(axis=1)
   Sg.append(top/bot)
   STg.append(top.sum()/bot.sum())
 
Sg=np.array(Sg) 
picklesave({'t':tg,'S':Sg},'Sg.pkl')
 
files = sorted(glob.glob('/home/users/laura.jackson/scratch/Nested/M20/nemo_d*1y*T.nc'))

tm=[]
Sm=[]
STm=[]
for f in files:
   tm.append(int(f.split('_')[3][:4]))
   c=iris.load(f,'so_abs')[0][0][:,900:1000,900:1000]
   top = (c.data*vol).sum(axis=2).sum(axis=1)
   bot = (~c.data.mask*vol).sum(axis=2).sum(axis=1)
   Sm.append(top/bot)
   STm.append(top.sum()/bot.sum())
 
Sm=np.array(Sm) 
picklesave({'t':tm,'S':Sm},'Sm.pkl')

bot=(~c.data.mask*vol).sum(axis=2).sum(axis=1)
picklesave(bot,'bot.pkl')

