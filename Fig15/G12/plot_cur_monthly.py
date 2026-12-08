import numpy as np
import xarray as xr
from matplotlib import pyplot as plt
import matplotlib as mpl
import cartopy.crs as ccrs
import cmocean
from utils import plot_field, e3_to_dep
from scipy import interpolate

# Input settings

# a) grid coordinates

domf = ['/data/users/diego.bruciaferri/Model_Config/GOSI/GOSI10_input_files/p3.0/domain_cfg_MEs_novf_4env_2930_r12_r16-r075-r040-r035_it2-r030.nc',
        '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10na+/v2/domain_cfg.nc',
        '/data/users/diego.bruciaferri/Model_Config/GOSI/GOSI10_input_files/eORCA12/p3.0/domain_cfg_12_MEs_novf_4env_2930_r12_r16-r075-r040-r035-r030-r025-r020-r015_itr3-r010.nc',
        ]


# b) output directory
mod_dir = ['/data/scratch/diego.bruciaferri/MARINE_VAL/u-dm257/',
           '/data/scratch/diego.bruciaferri/MARINE_VAL/u-ds686/mm/',
           '/data/scratch/diego.bruciaferri/MARINE_VAL/u-dn568/'
          ]


# c) output stem
mod_stm = ['nemo_dm257o_1m_',
           'nemo_ds686o_1m_',
           'nemo_dn568o_1m_',
          ]

# d) exp name
expname = ['u-dm257', 'u-ds686', 'u-dn568']

for exp in range(len(mod_dir)):

    if exp < (len(mod_dir)-1):
       i1 = 740
       i2 = 1170
       j1 = 730
       j2 = 1060
    else:
       i1 = 2362
       i2 = 3500
       j1 = 2100
       j2 = 2850

    # Loading domain geometry ------------------------------------------------------
    ds_d1 = xr.open_dataset(domf[exp]).rename_dims({'nav_lev':'z'}).squeeze()
    ds_d1 = ds_d1.isel({'x':slice(i1,i2), 'y':slice(j1,j2)})
    area_T = ds_d1.e1t * ds_d1.e2t
    area_U = ds_d1.e1u * ds_d1.e2u
    area_V = ds_d1.e1v * ds_d1.e2v
    pbat = False

    if pbat:
       bathy = ds_d1.bathy_metry.squeeze()
       #bathy = bathy.isel(x=slice(1, -1), y=slice(None, -1))

    yyyy = 2014
    mm   = 2

    yy1 = str(yyyy)

    if mm < 10:
       mm1 = '0'+str(mm)
    else:
       mm1 = str(mm)

    if mm+1 < 10:
       mm2 = '0'+str(mm+1)
    else:
       mm2 = str(mm+1)

    if mm == 12:
       mm2 = '01'
       yy2 = str(yyyy+1)
    else:
       yy2 = str(yyyy)

    date_mod = yy1+mm1+'01-'+ yy2+mm2+'01'

    # Computing speed -----------------------------------------------------------
    Tgrd = mod_dir[exp] + mod_stm[exp] + date_mod + '_grid-T.nc'
    Ugrd = mod_dir[exp] + mod_stm[exp] + date_mod + '_grid-U.nc'
    Vgrd = mod_dir[exp] + mod_stm[exp] + date_mod + '_grid-V.nc'
    print(Ugrd)
        
    ds_T = xr.open_dataset(Tgrd, chunks={}, drop_variables=("deptht")).squeeze()
    ds_U = xr.open_dataset(Ugrd, chunks={}, drop_variables=("depthu")).squeeze()
    ds_V = xr.open_dataset(Vgrd, chunks={}, drop_variables=("depthv")).squeeze()
    ds_T = ds_T.rename_dims({'deptht':'z'})
    ds_U = ds_U.rename_dims({'depthu':'z'})
    ds_V = ds_V.rename_dims({'depthv':'z'})

    ds_T = ds_T.isel({'x':slice(i1,i2), 'y':slice(j1,j2)})
    ds_U = ds_U.isel({'x':slice(i1,i2), 'y':slice(j1,j2)})
    ds_V = ds_V.isel({'x':slice(i1,i2), 'y':slice(j1,j2)})

    # Taking care of longitude discontinuity
    ds_U.coords["x"] = range(ds_U.dims["x"])
    ds_U.coords["y"] = range(ds_U.dims["y"])
    ds_V.coords["x"] = range(ds_V.dims["x"])
    ds_V.coords["y"] = range(ds_V.dims["y"])

    # Computing cell's volume
    vol_t = area_T * ds_T.thkcello
    vol_u = area_U * ds_U.thkcello
    vol_v = area_V * ds_V.thkcello

    # Interpolating (u,v) and (u2,v2) from U and V points on T points
    uT = (ds_U.uo * vol_u).rolling(x=2).mean().fillna(0.) / vol_t
    vT = (ds_V.vo * vol_v).rolling(y=2).mean().fillna(0.) / vol_t

    # Computing speed
    speed = np.sqrt(np.power(uT,2) + np.power(vT,2))
    speed = speed.where(speed>0.)

    # PLOTTING # ---------------------------------------------------------
    fig_path = "./"
    proj = ccrs.Mercator()
    cmap = "Blues_r" #"BrBG" #'hot'
    smin =  0.
    smax =  0.85
    step =  0.05
    cbar_extend='max'
    cbar_label='Current speed [$m \; s^{-1}$]'
    cbar_hor='horizontal'
    lon0 = 360 - 85.
    lon1 = 360
    lat0 = 15.
    lat1 = 55.

    map_lims = [lon0, lon1, lat0, lat1]
  
    if exp == 1:
       zooms = [[815-i1, 1080-i1],[779-j1, 910-j1]]
    else:
       zooms = None

    fig_name = expname[exp] + "-cur_speed_surf_" + date_mod + ".png"

    plot_field(fig_name, fig_path, lon=ds_d1.nav_lon, lat=ds_d1.nav_lat, var=speed[0,:,:],
               proj=proj, colmap=cmap, vmin=smin, vmax=smax, vstp=step, cbar_extend=cbar_extend,
               cbar_label=cbar_label, cbar_hor=cbar_hor, map_lims=map_lims,
               bathy=None,
               ticks=[0., .2, .4, .6, .8], ucur=None, vcur=None, land=None, 
               cmap_textcolor='black',zooms=zooms)
