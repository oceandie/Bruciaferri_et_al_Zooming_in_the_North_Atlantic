import numpy as np
import xarray as xr
from matplotlib import pyplot as plt
import matplotlib.gridspec as gridspec
import cartopy.crs as ccrs
from cartopy.mpl.gridliner import LATITUDE_FORMATTER, LONGITUDE_FORMATTER
import cartopy.feature as feature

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

# Gulf Stream region
i = [795, 1080]
j = [779,  904]
# Labrador Sea
ii = [905, 978]
jj = [908, 1020]
# Gibralta strait
iii = [1086, 1150]
jjj = [ 810,  865]


for exp in range(len(mod_dir)):

    # Loading domain geometry ------------------------------------------------------
    ds_d1 = xr.open_dataset(domf[exp]).rename_dims({'nav_lev':'z'}).squeeze()

    # Taking care of longitude discontinuity
    ds_d1 = ds_d1.assign_coords(nav_lon=ds_d1.nav_lon, nav_lat=ds_d1.nav_lat)
    ds_d1.coords["x"] = range(ds_d1.dims["x"])
    ds_d1.coords["y"] = range(ds_d1.dims["y"])

    area_T = ds_d1.e1t * ds_d1.e2t
    area_U = ds_d1.e1u * ds_d1.e2u
    area_V = ds_d1.e1v * ds_d1.e2v
    smsk_T = ds_d1.top_level

    # Get rid of discontinuity on lon grid 
    #(from https://gist.github.com/willirath/fbfd21f90d7f2a466a9e47041a0cee64)
    # see also https://docs.xarray.dev/en/stable/examples/multidimensional-coords.html
    after_discont = ~(smsk_T.coords["nav_lon"].diff("x", label="upper") > 0).cumprod("x").astype(bool)
    smsk_T.coords["nav_lon"] = (smsk_T.coords["nav_lon"] + 360 * after_discont)
    smsk_T = smsk_T.isel(x=slice(1, -1), y=slice(None, -1))
    smsk_T = smsk_T.where(smsk_T==0)

    pbat = False

    if pbat:
       bathy = ds_d1.bathy_metry.squeeze()
       #bathy = bathy.isel(x=slice(1, -1), y=slice(None, -1))
    else:
       bathy = None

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

    # Taking care of longitude discontinuity
    ds_U = ds_U.assign_coords(nav_lon=ds_T.nav_lon, nav_lat=ds_T.nav_lat)
    ds_V = ds_V.assign_coords(nav_lon=ds_T.nav_lon, nav_lat=ds_T.nav_lat)
    ds_U.coords["x"] = range(ds_U.dims["x"])
    ds_U.coords["y"] = range(ds_U.dims["y"])
    ds_V.coords["x"] = range(ds_V.dims["x"])
    ds_V.coords["y"] = range(ds_V.dims["y"])

    # Computing cell's volume
    vol_t = area_T * ds_T.thkcello[0,:,:]
    vol_u = area_U * ds_U.thkcello[0,:,:]
    vol_v = area_V * ds_V.thkcello[0,:,:]

    # Interpolating (u,v) and (u2,v2) from U and V points on T points
    uT = (ds_U.uo[0,:,:] * vol_u).rolling(x=2).mean().fillna(0.) / vol_t
    vT = (ds_V.vo[0,:,:] * vol_v).rolling(y=2).mean().fillna(0.) / vol_t

    # Computing speed
    speed = np.sqrt(np.power(uT,2) + np.power(vT,2))
    speed = speed.where(speed>0.)

    # Get rid of discontinuity on lon grid 
    #(from https://gist.github.com/willirath/fbfd21f90d7f2a466a9e47041a0cee64)
    # see also https://docs.xarray.dev/en/stable/examples/multidimensional-coords.html
    after_discont = ~(speed.coords["nav_lon"].diff("x", label="upper") > 0).cumprod("x").astype(bool)
    speed.coords["nav_lon"] = (speed.coords["nav_lon"] + 360 * after_discont)
    speed = speed.isel(x=slice(1, -1), y=slice(None, -1))

    # PLOTTING # ---------------------------------------------------------
    fig_path = "./"
    fig_name = expname[exp] + "-surf_cur_speed" + date_mod + ".png"
    proj = ccrs.Orthographic(central_longitude=-40.0, central_latitude=40.0) #ccrs.Mercator()
    smin =  0.
    smax =  0.8#0.5

    fig = plt.figure(figsize=(40,40))
    spec = gridspec.GridSpec(ncols=1, nrows=1, figure=fig)

    ax = fig.add_subplot(spec[:1], projection=proj)

    transform = ccrs.PlateCarree()

    # Grid settings
    gl_kwargs = dict()
    gl = ax.gridlines(**gl_kwargs)
    gl.xlines = False
    gl.ylines = False
    gl.top_labels = True
    gl.right_labels = True
    gl.xformatter = LONGITUDE_FORMATTER
    gl.yformatter = LATITUDE_FORMATTER
    gl.xlabel_style = {'size': 30, 'color': 'k'}
    gl.ylabel_style = {'size': 30, 'color': 'k'}

    print(speed.nav_lon)
    print(speed)

    ax.pcolormesh(speed.nav_lon,
                  speed.nav_lat,
                  speed,
                  cmap='Blues_r',
                  transform=transform,
                  zorder=1,
                  alpha=1.,
                  vmin=smin,
                  vmax=smax
    )

    ax.pcolormesh(smsk_T.nav_lon,
                  smsk_T.nav_lat,
                  smsk_T,
                  cmap="gray",
                  transform=transform,
                  zorder=2,
                  alpha=1.
    )

    if exp == 1:
       lwd=10

       lon = ds_d1.nav_lon
       lat = ds_d1.nav_lat

       ax.plot(lon[j[0]:j[1],i[0]], lat[j[0]:j[1],i[0]], '-',color='cyan', linewidth=lwd, transform=transform)
       ax.plot(lon[j[1],i[0]:i[1]], lat[j[1],i[0]:i[1]], '-',color='cyan', linewidth=lwd, transform=transform)
       ax.plot(lon[j[0]:j[1],i[1]], lat[j[0]:j[1],i[1]], '-',color='cyan', linewidth=lwd, transform=transform)
       ax.plot(lon[j[0],i[0]:i[1]], lat[j[0],i[0]:i[1]], '-',color='cyan', linewidth=lwd, transform=transform)

       ax.plot(lon[jj[0]:jj[1],ii[0]], lat[jj[0]:jj[1],ii[0]], '-',color='magenta', linewidth=lwd, transform=transform)
       ax.plot(lon[jj[1],ii[0]:ii[1]], lat[jj[1],ii[0]:ii[1]], '-',color='magenta', linewidth=lwd, transform=transform)
       ax.plot(lon[jj[0]:jj[1],ii[1]], lat[jj[0]:jj[1],ii[1]], '-',color='magenta', linewidth=lwd, transform=transform)
       ax.plot(lon[jj[0],ii[0]:ii[1]], lat[jj[0],ii[0]:ii[1]], '-',color='magenta', linewidth=lwd, transform=transform)

       ax.plot(lon[jjj[0]:jjj[1],iii[0]], lat[jjj[0]:jjj[1],iii[0]], '-',color='gold', linewidth=lwd, transform=transform)
       ax.plot(lon[jjj[1],iii[0]:iii[1]], lat[jjj[1],iii[0]:iii[1]], '-',color='gold', linewidth=lwd, transform=transform)
       ax.plot(lon[jjj[0]:jjj[1],iii[1]], lat[jjj[0]:jjj[1],iii[1]], '-',color='gold', linewidth=lwd, transform=transform)
       ax.plot(lon[jjj[0],iii[0]:iii[1]], lat[jjj[0],iii[0]:iii[1]], '-',color='gold', linewidth=lwd, transform=transform)

    plt.savefig(fig_name,bbox_inches="tight", pad_inches=0.1)
    print("done")
    plt.close()
