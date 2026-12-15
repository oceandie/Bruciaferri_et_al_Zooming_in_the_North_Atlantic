import iris
import numpy as np
import matplotlib.pyplot as plt
import glob
from misc_fileio_p3 import pickleread


d=pickleread('S4.pkl')
dl=pickleread('Sl.pkl')
dg=pickleread('Sg.pkl')
dm=pickleread('Sm.pkl')
bot=pickleread('bot.pkl')


z1=np.arange(75)
 
#plt.subplot(221) 
plt.figure()
plt.contourf(d['t'][:-1],z1[:67],(d['S'][:-1,:67].T-d['S'][0,:67].T[:,None])*bot[:67,None]*1028.,levels=np.array([-12,-10,-8,-6,-4,-2,0,2,4,6,8,10,12])*1.E15,cmap='RdBu_r',extend='both')
plt.colorbar()
plt.ylim(65,0)
plt.title('GOSI4 anom')  

#plt.subplot(222) 
plt.figure()
plt.contourf(dl['t'][:58],z1[:67],(dl['S'][:58,:67].T-d['S'][:58,:67].T)*bot[:67,None]*1028.,levels=np.array([-12,-10,-8,-6,-4,-2,0,2,4,6,8,10,12])*1.E15,cmap='RdBu_r',extend='both')
plt.colorbar()
plt.ylim(65,0)
plt.title('GOSI4.L20-GOSI4')  

#plt.subplot(223) 
plt.figure()
plt.contourf(dm['t'][:58],z1[:67],(dm['S'][:58,:67].T-d['S'][:58,:67].T)*bot[:67,None]*1028.,levels=np.array([-12,-10,-8,-6,-4,-2,0,2,4,6,8,10,12])*1.E15,cmap='RdBu_r',extend='both')
plt.colorbar()
plt.ylim(65,0)
plt.title('GOSI4.M20-GOSI4')  

#plt.subplot(224) 
plt.figure()
plt.contourf(dg['t'][:58],z1[:67],(dg['S'][:58,:67].T-d['S'][:58,:67].T)*bot[:67,None]*1028.,levels=np.array([-12,-10,-8,-6,-4,-2,0,2,4,6,8,10,12])*1.E15,cmap='RdBu_r',extend='both')
plt.colorbar()
plt.ylim(65,0)
plt.title('GOSI4.G12-GOSI4')  

plt.show()

