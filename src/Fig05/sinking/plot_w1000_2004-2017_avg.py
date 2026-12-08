import sys
import numpy as np
import xarray as xr
from matplotlib import pyplot as plt
import matplotlib as mpl
import cartopy.crs as ccrs
import cmocean
from utils import compute_masks, plot_var   
from lib import get_ij_from_lon_lat, get_poly_area_ij

# Input settings
# a) grid coordinates

domf = ['/data/users/diego.bruciaferri/Model_Config/GOSI/GOSI10_input_files/p3.0/domain_cfg_MEs_novf_4env_2930_r12_r16-r075-r040-r035_it2-r030.nc',
        '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10-ls_r20/closea_gosi10p3/1_domain_cfg.nc',
        '/data/users/diego.bruciaferri/Model_Config/GOSI/GOSI10_input_files/eORCA12/p3.0/domain_cfg_12_MEs_novf_4env_2930_r12_r16-r075-r040-r035-r030-r025-r020-r015_itr3-r010.nc'       
       ]

# b) main output directories
mod_dir = ['/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10p3_025/outputs/u-dm257/',
           '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10-ls_r20/outputs/u-dt898/',
           '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10p3_12/outputs/u-dn568/'
          ]

# c) output stems
Wfile = ['nemo_dm257o_average_20041201-20171201_grid_W.nc',    # GOSI4
         'nemo_1-dt898o_average_20041201-20171201_grid_W.nc',  # GOSI4_L20 zoom
         'nemo_dn568o_average_20041201-20151201_grid_W.nc'     # GOSI12
        ]

exp_id = ['dm257', 'dt898', 'dn586']
indx = [51, 44, 45]

for exp in range(len(domf)): 

    # Loading domain geometry
    ds_d = xr.open_dataset(domf[exp]).drop("nav_lev").rename_dims({'nav_lev':'z'}).squeeze()
    cut = False
    if exp == 0:
      i1 = 670
      i2 = 1200
      j1 = 750
      j2 = 1120
      cut = True
    elif exp == 2:
      i1 = 2400
      i2 = 3450
      j1 = 2270
      j2 = 3200
      cut = True

    if cut: ds_d = ds_d.isel({'x':slice(i1,i2), 'y':slice(j1,j2)})
    ds_d = compute_masks(ds_d, merge=True)
    nav_lon = ds_d.nav_lon
    nav_lat = ds_d.nav_lat
    bathy = ds_d.bathy_metry.squeeze()
    pbat = True

    #print(np.nanmin(nav_lon), np.nanmax(nav_lon))
    #print(np.nanmin(nav_lat), np.nanmax(nav_lat))

    # Loading NEMO file
    Wgrd = mod_dir[exp] + Wfile[exp]
    ds_W = xr.open_dataset(Wgrd, chunks={}).drop("depthw").rename_dims({'depthw':'z'}).squeeze()
    if cut: ds_W = ds_W.isel({'x':slice(i1,i2), 'y':slice(j1,j2)})

    # Interpolating at T-points
   
    # Computing cell's volume and area
    area  = ds_d.e1t * ds_d.e2t

    #print(ds_W.wo)
    #print(ds_d.e3w_0)
    #print(ds_d.e3t_0)

    # Interpolating w and from W to T points
    wT = ds_W.wo.where(ds_d.tmask==1)

    # Computing flux at 1000m
    day = 24. * 60. * 60.

    k = indx[exp]
    wk = wT.isel(z=k)

    # PLOTTING # --------------------------------------------------------------------------------

    # Model land
    land1 = wk.fillna(-999)
    land1 = land1.where(land1==-999)

    fig_name = exp_id[exp] + "_w" + str(k) + "_2004-2017.png"
    fig_path = "./"
    proj = ccrs.Mercator()
    cmap = 'coolwarm'
    smin = -50
    smax = 50
    step = 'pcolor'
    #cbar_extend='max'
    cbar_extend='both'
    cbar_label='$w$ [$m/day$]'
    cbar_hor='horizontal'
    lon0 = -62
    lon1 = -46
    lat0 = 54
    lat1 = 65
    map_lims = [lon0, lon1, lat0, lat1]

    plot_var(fig_name, fig_path, lon=nav_lon, lat=nav_lat, var=wk*day,
             proj=proj, colmap=cmap, vmin=smin, vmax=smax, vstp=step, cbar_extend=cbar_extend,
             cbar_label=cbar_label, cbar_hor=cbar_hor, map_lims=map_lims, ticks=[-50,0,50],
             land=None, cmap_textcolor='black', bathy=bathy, lon_bat=nav_lon, lat_bat=nav_lat)

