import numpy as np
import xarray as xr
from matplotlib import pyplot as plt
import matplotlib as mpl
import cartopy.crs as ccrs
import cmocean
from utils import plot_field, e3_to_dep
from scipy import interpolate

# Input settings -----------------------------------------------------------------
# Eddies tracking files
mod_dir = [
           '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/aviso_eddies/',
           '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10p3_025/outputs/u-do771/',
           '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10na+/v2/outputs/u-dt227/',
           '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10p3_12/outputs/u-dp430/'
          ]


# d) output stem
spin = ['anticyclonic', 'cyclonic']
Tfile = '_density_14years_10minlifetime.nc'

exp_id = ['aviso','u-do771','u-dt227','u-dp430']

for s in spin:
    for exp in range(len(exp_id)):

        print(s, exp_id[exp])

        Tgrd = mod_dir[exp] + exp_id[exp] + "_" + s + Tfile
        dso = xr.open_dataset(Tgrd, chunks={}).squeeze()
        lon1 = dso.longitude
        lat1 = dso.latitude
        density =  dso["unknown"].squeeze()   
 
        lon = lon1.expand_dims(dim={"latitude": len(lat1)})
        lat = lat1.expand_dims(dim={"longitude": len(lon1)}).T

        # PLOTTING # ---------------------------------------------------------
        fig_name = exp_id[exp] + "_2005-2018_"+s+"_density_14years_10minlifetime.png"
        fig_path = "./"
        proj = ccrs.PlateCarree() #ccrs.Mercator()
        cmap = 'gist_stern_r' # 'cubehelix_r' #'coolwarm' #'seismic' #'bwr'
        smin = 0
        smax = 300
        step = 'pcolor'
        cbar_extend='max'
        cbar_label='Eddies density'
        cbar_hor='horizontal'
        lon0 = 360 - 82.
        lon1 = 360
        lat0 = 20
        lat1 = 70.
        Ticks = [0,100,200,300]

        map_lims = [lon0, lon1, lat0, lat1]

        plot_field(fig_name, fig_path, lon=lon, lat=lat, var=density, 
                   proj=proj, colmap=cmap, vmin=smin, vmax=smax, vstp=step, cbar_extend=cbar_extend, 
                   cbar_label=cbar_label, cbar_hor=cbar_hor, map_lims=map_lims, 
                   ticks=Ticks, ucur=None, vcur=None, land=None, cmap_textcolor='white', secs=False)

