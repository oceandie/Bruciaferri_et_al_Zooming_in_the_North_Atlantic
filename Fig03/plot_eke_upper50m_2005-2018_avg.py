import sys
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

domf = ['/data/users/diego.bruciaferri/Model_Config/GOSI/GOSI10_input_files/p3.0/domain_cfg_MEs_novf_4env_2930_r12_r16-r075-r040-r035_it2-r030.nc',
        '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10na+/v2/domain_cfg.nc',
        '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10-gs_r12/closea_gosi10p3/domain_cfg.nc'       
       ]

# b) main output directories
mod_dir = ['/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10p3_025/outputs/u-dm257/',
           '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10na+/v2/outputs/u-ds686/',
           '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10-gs_r12/outputs/u-do946/'
          ]

# c) output stems
Tfile = ['nemo_dm257o_average_2005-2017_EKE_grid_T.nc',  # GOSI10p3
         'nemo_ds686o_average_2005-2017_EKE_grid_T.nc',  # GOSI10na+
         'nemo_do946o_average_2005-2017_EKE_grid_T.nc'   # GOSI10-G12
        ]

exp_id = ['dm257','ds686','do946']


for exp in range(len(domf)): 

    if exp > 0:
       zooms = [[815-670, 1080-670],[779-750, 910-750]]
    else:
       zooms = None

    # Loading domain geometry
    ds_d = xr.open_dataset(domf[exp]).rename_dims({'nav_lev':'z'}).squeeze()
    ds_d = ds_d.isel({'x':slice(670,1200), 'y':slice(750,1120)})
    nav_lon = ds_d.nav_lon
    nav_lat = ds_d.nav_lat
    bathy = ds_d.bathy_metry.squeeze()
    pbat = True

    # Computing model levels depth
    gdepw, gdept = e3_to_dep(ds_d.e3w_0, ds_d.e3t_0)

    # Loading NEMO file
    Tgrd = mod_dir[exp] + Tfile[exp]
    ds_T = xr.open_dataset(Tgrd, chunks={}).squeeze()
    ds_T = ds_T.isel({'x':slice(670,1200), 'y':slice(750,1120)})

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
    lat1 = 58.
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
             land=None, cmap_textcolor='black',bathy=bathy,lon_bat=eke.nav_lon, lat_bat=eke.nav_lat,
             zooms=zooms)

