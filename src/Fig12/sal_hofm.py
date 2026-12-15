import iris
import numpy as np
import matplotlib.pyplot as plt
import glob
from misc_fileio_p3 import pickleread, picklesave
import os
ROOT = os.environ["NATL_ZOOMS_DATA"]  # root of the Zenodo input archive (NAtl_zooms_data/)
# The archived mesh mask and annual grid_T files are already cut to the
# analysis box y=900:1000, x=900:1000 of the eORCA025 grid, so they are read whole.

meshf = ROOT + '/domains/GOSI4/mesh_mask_MEs_novf_4env_2930_r12_r16-r075-r040-r035_it2-r030.nc'
dx=iris.load(meshf,'e1t')[0]
dy=iris.load(meshf,'e2t')[0]
dz=iris.load(meshf,'e3t_0')[0][0]
vol=dx.data*dy.data*dz.data

files = sorted(glob.glob(ROOT + '/simulations/GOSI4/u-dm257/annual/*1y*T.nc'))

t=[]
S=[]
ST=[]
for f in files:
   t.append(int(os.path.basename(f).split('_')[3][:4]))
   c=iris.load(f,'so_abs')[0][0]
   top = (c.data*vol).sum(axis=2).sum(axis=1)
   bot = (~c.data.mask*vol).sum(axis=2).sum(axis=1)
   S.append(top/bot)
   ST.append(top.sum()/bot.sum())    
   
S=np.array(S)
picklesave({'t':t,'S':S},'S4.pkl')

   
files = sorted(glob.glob(ROOT + '/simulations/GOSI4.L20/u-dt898/annual/nemo_d*1y*T.nc'))

tl=[]
Sl=[]
STl=[]
for f in files:
   tl.append(int(os.path.basename(f).split('_')[3][:4]))
   c=iris.load(f,'so_abs')[0][0]
   top = (c.data*vol).sum(axis=2).sum(axis=1)
   bot = (~c.data.mask*vol).sum(axis=2).sum(axis=1)
   Sl.append(top/bot)
   STl.append(top.sum()/bot.sum())
 

Sl=np.array(Sl) 
picklesave({'t':tl,'S':Sl},'Sl.pkl')
 
files = sorted(glob.glob(ROOT + '/simulations/GOSI4.G12/u-do946/annual/nemo_d*1y*T.nc'))

tg=[]
Sg=[]
STg=[]
for f in files:
   tg.append(int(os.path.basename(f).split('_')[3][:4]))
   c=iris.load(f,'so_abs')[0][0]
   top = (c.data*vol).sum(axis=2).sum(axis=1)
   bot = (~c.data.mask*vol).sum(axis=2).sum(axis=1)
   Sg.append(top/bot)
   STg.append(top.sum()/bot.sum())
 
Sg=np.array(Sg) 
picklesave({'t':tg,'S':Sg},'Sg.pkl')
 
files = sorted(glob.glob(ROOT + '/simulations/GOSI4.M20/u-do240/annual/nemo_d*1y*T.nc'))

tm=[]
Sm=[]
STm=[]
for f in files:
   tm.append(int(os.path.basename(f).split('_')[3][:4]))
   c=iris.load(f,'so_abs')[0][0]
   top = (c.data*vol).sum(axis=2).sum(axis=1)
   bot = (~c.data.mask*vol).sum(axis=2).sum(axis=1)
   Sm.append(top/bot)
   STm.append(top.sum()/bot.sum())
 
Sm=np.array(Sm) 
picklesave({'t':tm,'S':Sm},'Sm.pkl')

bot=(~c.data.mask*vol).sum(axis=2).sum(axis=1)
picklesave(bot,'bot.pkl')

