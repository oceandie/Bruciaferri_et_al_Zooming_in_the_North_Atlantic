import numpy as np
import xarray as xr
from matplotlib import pyplot as plt
import matplotlib as mpl
import cartopy.crs as ccrs
import cmocean
from utils import plot_field, e3_to_dep
from scipy import interpolate

# Input settings -----------------------------------------------------------------
# a) 025 horiz. grid coordinates
domf = ['/data/users/diego.bruciaferri/Model_Config/GOSI/GOSI10_input_files/p1.0/domcfg_eORCA025_v3.2_r42.nc',
        '/data/users/diego.bruciaferri/Model_Config/GOSI/GOSI10_input_files/p1.0/domcfg_eORCA025_v3.2_r42.nc',
        '/data/users/diego.bruciaferri/Model_Config/GOSI/GOSI10_input_files/p1.0/domcfg_eORCA025_v3.2_r42.nc',
        '/data/users/diego.bruciaferri/Model_Config/GOSI/GOSI10_input_files/p1.0/domcfg_eORCA025_v3.2_r42.nc'
       ]
       
# c) main output directories
mod_dir = ['/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10p3_025/outputs/u-dm257/',
           '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10-gs_r12/outputs/u-do946/',
           '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10-ls_r20/outputs/u-dt898/', 
           '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10-gb_r20/outputs/loc_MEs/u-do240/'
          ]


# d) output stems
Tfile = ['nemo_dm257o_1958-1968_mean_psi_NA.nc',  # GOSI4
         'nemo_do946o_1958-1968_mean_psi_NA.nc',  # GOSI4.G12
         'nemo_dt898o_1958-1968_mean_psi_NA.nc',  # GOSI4.L20
         'nemo_do240o_1958-1968_mean_psi_NA.nc'  # GOSI4.M20
        ]


exp_id = ['dm257','do946','dt898','do240']
lab_id = ['GOSI4','GOSI.G12','GOSI4.L20','GOSI4.M20']

pbat = True

for exp in range(len(exp_id)):

    print(exp_id[exp])

    i1=670
    i2=1200
    j1=750
    j2=1120

    ds_d = xr.open_dataset(domf[exp]).rename_dims({'nav_lev':'z'}).squeeze()
    nav_lon = ds_d.nav_lon
    nav_lat = ds_d.nav_lat
    
    if pbat:
       bathy = ds_d.bathy_metry.squeeze()
       bathy = bathy.isel(x=slice(1, -1), y=slice(None, -1))
       bathy = bathy.isel(x=slice(i1,i2), y=slice(j1,j2))
    else:
       bathy = None

    Tgrd = mod_dir[exp] + Tfile[exp]
    ds_T = xr.open_dataset(Tgrd, chunks={}).squeeze()

    # Taking care of longitude discontinuity
    ds_T = ds_T.assign_coords(nav_lon=nav_lon, nav_lat=nav_lat)
    ds_T.coords["x"] = range(ds_T.dims["x"])
    ds_T.coords["y"] = range(ds_T.dims["y"])

    psi = ds_T['sobarstf'].squeeze() / 1.0e6 # in Sv

    # Get rid of discontinuity on lon grid 
    #(from https://gist.github.com/willirath/fbfd21f90d7f2a466a9e47041a0cee64)
    # see also https://docs.xarray.dev/en/stable/examples/multidimensional-coords.html
    after_discont = ~(psi.coords["nav_lon"].diff("x", label="upper") > 0).cumprod("x").astype(bool)
    psi.coords["nav_lon"] = (psi.coords["nav_lon"] + 360 * after_discont)
    psi = psi.isel(x=slice(1, -1), y=slice(None, -1))
    psi = psi.isel({'x':slice(i1,i2), 'y':slice(j1,j2)})
 
    if exp == 0: psi_cntrl = psi

    if exp > 0:

       diff = psi - psi_cntrl

       # PLOTTING # ---------------------------------------------------------
       fig_name = "diff_" + exp_id[exp] + "-" + exp_id[0] + "_psi_1958-1968_mean.png"
       fig_path = "./"
       proj = ccrs.Mercator()
       cmap = 'coolwarm' #'seismic' #'bwr'
       smin = -5
       smax =  5.25
       step =  .25
       cbar_extend='both'
       cbar_label='$\psi_{' + lab_id[exp] + '} - \psi_{GOSI4}$ [Sv]'
       cbar_hor='horizontal'
       lon0 = 360 - 82.
       lon1 = 360
       lat0 = 20
       lat1 = 70.
       Ticks = [-5,-2.5,0,2.5,5]

       map_lims = [lon0, lon1, lat0, lat1]
       cn_lev = [500., 1000., 2000., 3000.] 

       plot_field(fig_name, fig_path, lon=psi.nav_lon, lat=psi.nav_lat, var=diff, 
                  proj=proj, colmap=cmap, vmin=smin, vmax=smax, vstp=step, cbar_extend=cbar_extend, 
                  cbar_label=cbar_label, cbar_hor=cbar_hor, map_lims=map_lims, 
                  bathy=bathy, lon_bat=psi.nav_lon, lat_bat=psi.nav_lat, cn_lev=cn_lev, 
                  ticks=Ticks, ucur=None, vcur=None, land=None, cmap_textcolor='white')
