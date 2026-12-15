import sys
import os
ROOT = os.environ["NATL_ZOOMS_DATA"]  # root of the Zenodo input archive (NAtl_zooms_data/)
sys.path.append('../')
import numpy as np
import xarray as xr
from matplotlib import pyplot as plt
import matplotlib as mpl
import matplotlib.colors as colors
import cartopy.crs as ccrs
import cmocean
from utils import plot_var, e3_to_dep   
from scipy import interpolate

# Input settings
# a) grid coordinates

domf = ['/path/to/zenodo_25010184/domain_cfg_12_MEs_novf_4env_2930_r12_r16-r075-r040-r035-r030-r025-r020-r015_itr3-r010.nc'
       ]

# b) main output directories
mod_dir = [ROOT + '/simulations/GOSI12/u-dn568/means/',
          ]

# c) output stems
Tfile = ['nemo_dn568o_average_2005-2017_EKE_grid_T.nc',  # GOSI10p3-1/12
        ]

exp_id = ['dn568']


for exp in range(len(domf)): 

    # Loading domain geometry
    ds_d = xr.open_dataset(domf[exp]).rename_dims({'nav_lev':'z'}).squeeze()
    ds_d = ds_d.isel(x=slice(2400,3450), y=slice(2270,3200))
    nav_lon = ds_d.nav_lon
    nav_lat = ds_d.nav_lat
    bathy = ds_d.bathy_metry.squeeze()
    pbat = True

    # Computing model levels depth
    gdepw, gdept = e3_to_dep(ds_d.e3w_0, ds_d.e3t_0)

    # Loading NEMO file
    Tgrd = mod_dir[exp] + Tfile[exp]
    ds_T = xr.open_dataset(Tgrd, chunks={}).squeeze()
    ds_T = ds_T.isel(x=slice(2400,3450), y=slice(2270,3200))

    # Taking care of longitude discontinuity and computing spped
    ds_T = ds_T.assign_coords(nav_lon=nav_lon, nav_lat=nav_lat)
    ds_T.coords["x"] = range(ds_T.dims["x"])
    ds_T.coords["y"] = range(ds_T.dims["y"])

    eke = ds_T['eke'].squeeze() * 10.**4 # cm2/s2
    #eke = np.log10(eke)

    # Get rid of discontinuity on lon grid 
    #(from https://gist.github.com/willirath/fbfd21f90d7f2a466a9e47041a0cee64)
    # see also https://docs.xarray.dev/en/stable/examples/multidimensional-coords.html
    after_discont = ~(eke.coords["nav_lon"].diff("x", label="upper") > 0).cumprod("x").astype(bool)
    eke.coords["nav_lon"] = (eke.coords["nav_lon"] + 360 * after_discont)
    eke = eke.isel(x=slice(1, -1), y=slice(None, -1))
    if pbat:
       bathy = bathy.isel(x=slice(1, -1), y=slice(None, -1))
       pbat = False

    eke50m = eke.isel(z=slice(None,19))
    e3t50m = ds_d.e3t_0.isel(x=slice(1, -1), y=slice(None, -1), z=slice(None,19)) 
    ekeavg = (eke50m*e3t50m).sum(dim="z") / e3t50m.sum(dim="z")
    
    # PLOTTING # --------------------------------------------------------------------------------

    # Model land
    land1 = eke.fillna(-999)
    land1 = land1.where(land1==-999)

    fig_name = exp_id[exp] + "_eke_2010-2015.png"
    fig_path = "./"
    proj = ccrs.Mercator()
    #cmap = 'nipy_spectral'
    smin = 0.
    smax = 1000.
    #step = [0,2,4,6,8,10,28,46,64,82,100,280,460,640,820,1000] #1.
    step = [0,5,10,40,70,100,200,300,400,500,600,700,800,900,1000]
    cbar_extend='max'
    #cbar_extend='both'
    cbar_label='EKE [$cm^{2} \; s^{-2}$]'
    cbar_hor='horizontal'
    lon0 = 360 - 82.
    lon1 = 360
    lat0 = 20
    lat1 = 58
    map_lims = [lon0, lon1, lat0, lat1]

    #cmap = colors.ListedColormap(['purple','indigo','darkblue',
    #                              'dodgerblue','deepskyblue','lightskyblue',
    #                              'lime','greenyellow','yellow','gold','orange',
    #                              'darkorange','orangered','red','firebrick',
    #                              'darkred','dimgray','darkgray','lightgray','whitesmoke'])

    cmap = colors.ListedColormap(['blue','dodgerblue','deepskyblue','cyan',
                                  'lime','limegreen','greenyellow','yellow','gold','orange',
                                  'darkorange','orangered','red','firebrick','indigo'
                                  ])

    fig_name = exp_id[exp] + "_eke_2005-2018_upper50m.png"

    plot_var(fig_name, fig_path, lon=eke.nav_lon, lat=eke.nav_lat, var=ekeavg,
             proj=proj, colmap=cmap, vmin=smin, vmax=smax, vstp=step, cbar_extend=cbar_extend,
             cbar_label=cbar_label, cbar_hor=cbar_hor, map_lims=map_lims, ticks=[0,10,100,1000],
             land=None, cmap_textcolor='black',bathy=bathy,lon_bat=eke.nav_lon, lat_bat=eke.nav_lat)

