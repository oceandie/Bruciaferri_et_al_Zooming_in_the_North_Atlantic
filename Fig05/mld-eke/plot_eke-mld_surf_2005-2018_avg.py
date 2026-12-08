import sys
import numpy as np
import xarray as xr
from matplotlib import pyplot as plt
import matplotlib as mpl
import matplotlib.colors as colors
import cartopy.crs as ccrs
import cmocean
from utils import plot_2vars, e3_to_dep   
from scipy import interpolate

# Input settings
# a) grid coordinates
domf = ['/data/users/diego.bruciaferri/Model_Config/GOSI/GOSI10_input_files/p3.0/domain_cfg_MEs_novf_4env_2930_r12_r16-r075-r040-r035_it2-r030.nc',
        '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10-ls_r20/closea_gosi10p3/domain_cfg.nc',
        '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10na+/v2/domain_cfg.nc'       
       ]

# b) main output directories
mod_dir = ['/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10p3_025/outputs/u-dm257/',
           '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10-ls_r20/outputs/u-dt898/',
           '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10na+/v2/outputs/u-ds686/'
          ]

# c) output stems
Tfile1 = ['nemo_dm257o_average_2005-2017_EKE_grid_T.nc',   # GOSI10p3
          'nemo_dt898o_average_2005-2017_EKE_grid_T.nc',   # GOSI10-ls_r20
          'nemo_ds686o_average_2005-2017_EKE_grid_T.nc'    # GOSI10na+
         ]

Tfile2 = ['nemo_dm257o_average_march_2005-2017_grid-T.nc', # GOSI10p3
          'nemo_dt898o_average_march_2005-2017_grid-T.nc', # GOSI10-ls_r20
          'nemo_ds686o_average_march_2005-2017_grid-T.nc'  # GOSI10na+
         ]

exp_id = ['dm257', 'dt898', 'ds686']

pbat = True

for exp in range(len(domf)): 

    # Loading domain geometry
    ds_d = xr.open_dataset(domf[exp]).rename_dims({'nav_lev':'z'}).squeeze()
    ds_d = ds_d.isel({'x':slice(670,1200), 'y':slice(750,1120)})
    nav_lon = ds_d.nav_lon
    nav_lat = ds_d.nav_lat
    if pbat: bathy = ds_d.bathy_metry.squeeze()

    # Computing model levels depth
    gdepw, gdept = e3_to_dep(ds_d.e3w_0, ds_d.e3t_0)

    # Loading NEMO file for EKE ----------------------------------------------------------------
    Tgrd = mod_dir[exp] + Tfile1[exp]
    ds_T = xr.open_dataset(Tgrd, chunks={}).squeeze()
    ds_T = ds_T.isel({'x':slice(670,1200), 'y':slice(750,1120)})

    # Taking care of longitude discontinuity and computing speed
    ds_T = ds_T.assign_coords(nav_lon=nav_lon, nav_lat=nav_lat)
    ds_T.coords["x"] = range(ds_T.dims["x"])
    ds_T.coords["y"] = range(ds_T.dims["y"])

    eke = ds_T['eke'].squeeze() * 10.**4 # cm2/s2
    #eke = np.log10(eke)
    del ds_T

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

    # Loading NEMO file for MLD -----------------------------------------------------------------
    Tgrd = mod_dir[exp] + Tfile2[exp]
    ds_T = xr.open_dataset(Tgrd, chunks={}).squeeze()
    ds_T = ds_T.isel({'x':slice(670,1200), 'y':slice(750,1120)})

    # Taking care of longitude discontinuity and computing spped
    ds_T = ds_T.assign_coords(nav_lon=nav_lon, nav_lat=nav_lat)
    ds_T.coords["x"] = range(ds_T.dims["x"])
    ds_T.coords["y"] = range(ds_T.dims["y"])

    mld = ds_T['somxzint1'].squeeze() # m
    del ds_T

    # Get rid of discontinuity on lon grid 
    #(from https://gist.github.com/willirath/fbfd21f90d7f2a466a9e47041a0cee64)
    # see also https://docs.xarray.dev/en/stable/examples/multidimensional-coords.html
    after_discont = ~(mld.coords["nav_lon"].diff("x", label="upper") > 0).cumprod("x").astype(bool)
    mld.coords["nav_lon"] = (mld.coords["nav_lon"] + 360 * after_discont)
    mld = mld.isel(x=slice(1, -1), y=slice(None, -1))

    # PLOTTING # --------------------------------------------------------------------------------

    # Model land
    land1 = eke.fillna(-999)
    land1 = land1.where(land1==-999)

    fig_path = "./"
    proj = ccrs.Mercator()
    #cmap = 'nipy_spectral'
    smin = 0.
    smax = 450. #600.
    #step = 1.
    step = [0,30,60,90,110,130,150,170,190,210,270,330,390,450]#,510,570]
    cbar_extend='max'
    #cbar_extend='both'
    cbar_label='EKE [$cm^{2} \; s^{-2}$]'
    cbar_hor='horizontal'
    lon0 = 294
    lon1 = 319
    lat0 = 52.5
    lat1 = 66
    map_lims = [lon0, lon1, lat0, lat1]
    cn_lev = [700., 1000., 1200., 1500.]

    cmap = colors.ListedColormap(['blue','dodgerblue','deepskyblue','cyan',
                                  'lime','limegreen','yellowgreen','yellow','gold','orange',
                                  'darkorange','orangered','red','firebrick','indigo'
                                  ])

    fig_name = exp_id[exp] + "_eke-mld_upper-50m_avg_2005-2018.png"

    plot_2vars(fig_name, fig_path, 
               lon1=mld.nav_lon, lat1=mld.nav_lat, var1=mld,
               lon2=eke.nav_lon, lat2=eke.nav_lat, var2=ekeavg,
               proj=proj, colmap=cmap, vmin=smin, vmax=smax, vstp=step, cbar_extend=cbar_extend,
               cbar_label=cbar_label, cbar_hor=cbar_hor, map_lims=map_lims, ticks=[0,90,150,210,450],
               cn_lev=cn_lev, land=None, cmap_textcolor='black',
               bathy=bathy,lon_bat=eke.nav_lon, lat_bat=eke.nav_lat)
