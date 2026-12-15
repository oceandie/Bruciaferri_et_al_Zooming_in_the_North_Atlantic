from misc_fileio_p3 import pickleread
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from scipy import stats

def correlate(x,y):
    return stats.pearsonr(x,y)

D=pickleread('LAB_MXL.pkl')
S=pickleread('SSSav.pkl')
M=pickleread('rapid_z_max.pkl')


def doplt(x,y,keys,cols,names,title):
   xx=[]
   yy=[]
   for k in keys:
      plt.scatter(x[k],y[k],marker='x',s=50,color=cols[k],label=names[k])
      xx.append(x[k])
      yy.append(y[k])
   xo=x['obs']
   yo=y['obs']
   xe=x['err']
   ye=y['err']
   square=Rectangle((xo-xe,yo-ye),2*xe,2*ye,facecolor='k',alpha=0.2,label='obs')
   ax=plt.gca()
   ax.add_patch(square)
   plt.grid()
   plt.title(title)
   print(correlate(np.array(xx),np.array(yy)))
   
cols={'u-dm257':'b', 'u-dn568':'r',  'u-ds686':'g','u-do946':'c',  'u-dt898':'m', 'u-do240':'y'}
names={'u-dm257':'GOSI4', 'u-dn568':'GOSI12', 'u-ds686':'GOSI4.NA+', 'u-do946':'GOSI4.G12',  'u-dt898':'GOSI4.L20','u-do240':'GOSI4.M20'}
keys=['u-dm257',  'u-dn568', 'u-ds686', 'u-do946','u-dt898', 'u-do240']#list(S.keys())

#plt.subplot(121)
doplt(S,D,keys,cols,names,'')
plt.ylabel('LS MLD (m)')
plt.xlabel('LS SSS (PSU)')
#plt.subplot(122)
plt.figure()
doplt(S,M,keys,cols,names,'')
plt.xlabel('LS SSS (PSU)')
plt.ylabel('AMOC 26N (Sv)')
plt.legend()
plt.show()





