import numpy as np
import xarray as xr
from matplotlib import pyplot as plt
import matplotlib as mpl
import cartopy.crs as ccrs
import cmocean
from utils import plot_field, e3_to_dep
from scipy import interpolate

# Input settings -----------------------------------------------------------------

# a) Geometry files
domm = ['/data/users/diego.bruciaferri/Model_Config/GOSI/GOSI10_input_files/p3.0/domain_cfg_MEs_novf_4env_2930_r12_r16-r075-r040-r035_it2-r030.nc',
        '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10-gs_r12/closea_gosi10p3/domain_cfg.nc',
        '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10-ls_r20/closea_gosi10p3/domain_cfg.nc',
        '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10-gb_r20/closea_gosi10p3/loc_MEs/domain_cfg.nc',
       ]
       
# c) main output directories
mod_dir = ['/home/users/laura.jackson/workspace3/Nested26/Slevels/', 
           '/home/users/laura.jackson/workspace3/Nested26/Slevels/', 
           '/home/users/laura.jackson/workspace3/Nested26/Slevels/',
           '/home/users/laura.jackson/workspace3/Nested26/Slevels/', 
          ]

# d) output stems
Tfile = ['S_lev45_win2_GOSI4.nc', # GOSI10p3@1/4
         'S_lev45_win2_G12.nc',   # GOSI10-gs_r12
         'S_lev45_win2_L20.nc',   # GOSI10-ls_r20
         'S_lev45_win2_M20.nc',   # GOSI10-gb_r20-loc_MEs
        ]

exp_id = ['dm257', 'do946', 'dt898', 'do240']

pbat = True
zdep = [500., 1000., 2000]

# For models, cutting out only the North Atlantic
i1 = 900
i2 = 1500
j1 = 800
j2 = 1200

zooms = [ None, 
          None, #[ [ [795-i1,  1080-i1], [779-j1,  904-j1] ] ],
          None, #[ [ [905-i1,   978-i1], [908-j1, 1020-j1] ] ],
          None, #[ [ [1086-i1, 1150-i1], [810-j1,  865-j1] ] ],
        ]

pbat = False

varnum = ["", "_0", "_1", "_2", "_3"] 

for s in range(5):

    var = varnum[s]

    for exp in range(len(exp_id)):

        print(exp_id[exp])

        if not pbat:    
           ds_m = xr.open_dataset(domm[exp]).rename_dims({'nav_lev':'z'}).squeeze()
           nav_lon = ds_m.nav_lon.isel(x=slice(i1,i2), y=slice(j1,j2))
           nav_lat = ds_m.nav_lat.isel(x=slice(i1,i2), y=slice(j1,j2))
           z = ds_m.nav_lev
           #print(nav_lon)

           bathy = ds_m.bathy_metry.squeeze()
           #bathy = bathy.isel(x=slice(1, -1), y=slice(None, -1))
           bathy = bathy.isel(x=slice(i1,i2), y=slice(j1,j2))
           pbat = True

        Tgrd = mod_dir[exp] + Tfile[exp]
        ds_T = xr.open_dataset(Tgrd, chunks={}).rename_dims({'dim0':'y','dim1':'x'}).squeeze()

        #print(ds_T)

        # Taking care of longitude discontinuity
        ds_T = ds_T.assign_coords(nav_lon=nav_lon, nav_lat=nav_lat)
        ds_T.coords["x"] = range(ds_T.dims["x"])
        ds_T.coords["y"] = range(ds_T.dims["y"])

        so = ds_T['so_abs'+var].squeeze()

        if exp == 0:
           so_cnt = so
        else:
 
           # PLOTTING # ---------------------------------------------------------
           land = float(z[45].values)
           #print(land)
           smin = -0.2
           smax =  0.21 
           step =  0.01 #[-0.65,-0.55,-0.45,-0.35,-0.25,-0.15,-0.05,0.05,0.15,0.25,0.35,0.45,0.55,0.65] #0.05
           Ticks = [-0.2, -0.1, 0., 0.1, 0.2]

           fig_name = exp_id[exp] + "-dm257_abs_sal_" + str(s) + ".png"
           fig_path = "./"
           proj = ccrs.Mercator()
           cmap = 'seismic' #'bwr'
           cbar_extend='both'
           cbar_label='Absolute Salinity'
           cbar_hor='horizontal'
           lon0 = -62.
           lon1 = 0
           lat0 = 28
           lat1 = 70.

           map_lims = [lon0, lon1, lat0, lat1]
           cn_lev = [500., 1000., 2000., 3000.] 

           anom_from_cnt = so - so_cnt 
 
           #print(np.nanmin(anom_from_cnt), np.nanmax(anom_from_cnt))
           plot_field(fig_name, fig_path, lon=so.nav_lon, lat=so.nav_lat, var=anom_from_cnt, 
                      proj=proj, colmap=cmap, vmin=smin, vmax=smax, vstp=step, cbar_extend=cbar_extend, 
                      cbar_label=cbar_label, cbar_hor=cbar_hor, map_lims=map_lims, 
                      bathy=bathy, lon_bat=so.nav_lon, lat_bat=so.nav_lat, cn_lev=cn_lev, 
                      ticks=Ticks, ucur=None, vcur=None, nests=zooms[exp], land=land, cmap_textcolor='black')

