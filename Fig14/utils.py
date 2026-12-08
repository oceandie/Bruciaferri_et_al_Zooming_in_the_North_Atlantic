#!/usr/bin/env python

#     |------------------------------------------------------------|
#     | Author: Diego Bruciaferri                                  |
#     | Date and place: 07-09-2021, Met Office, UK                 |
#     |------------------------------------------------------------|


import os
from os.path import join, isfile, basename, splitext
import glob
import numpy as np
from matplotlib import pyplot as plt
import matplotlib.gridspec as gridspec
from mpl_toolkits.axes_grid1.inset_locator import inset_axes
import matplotlib.colors
import matplotlib.path as mpath
import xarray as xr
from xnemogcm import open_domain_cfg, open_nemo
import cartopy.crs as ccrs
from cartopy.mpl.gridliner import LATITUDE_FORMATTER, LONGITUDE_FORMATTER
import cartopy.mpl.ticker as ctk
import cartopy.feature as feature
import cmocean

def plot_field(fig_name, fig_path, lon, lat, var, proj, colmap, vmin, vmax, vstp, cbar_extend, cbar_label, cbar_hor, map_lims, bathy=None, lon_bat=None, lat_bat=None, cn_lev=None, ticks=None, ucur=None, vcur=None, nests=None, land=None, cmap_textcolor='w'):

    fig = plt.figure(figsize=(20,20), dpi=100)
    spec = gridspec.GridSpec(ncols=1, nrows=1, figure=fig)

    ax = fig.add_subplot(spec[:1], projection=proj)
    ax.set_facecolor('silver')

    ax.coastlines(color='black', linestyle='-', alpha=1)
    if land is not None:
       if isinstance(land, float):
          msk = xr.where(bathy >= land,0,1)
          #print(msk)
          coland = 'gray'
       else:
          coland = land
       ax.add_feature(feature.LAND, color=coland, edgecolor='black', zorder=10)
    else:
       ax.add_feature(feature.LAND, color='gray', edgecolor='black', zorder=10)

    if isinstance(vstp, list):
       CN_LEV = vstp
       n = int(len(CN_LEV)/2)
       x = 0.5
       lower = plt.cm.seismic(np.linspace(0, x, n-1))
       white = np.ones((1,4))
       upper = plt.cm.seismic(np.linspace(1-x, 1, n))
       colors = np.vstack((lower, white, upper))
       tmap = matplotlib.colors.LinearSegmentedColormap.from_list("tmap", colors)
    elif vstp != 'pcolor':
       CN_LEV = np.arange(vmin, vmax, vstp)
       n = int(len(CN_LEV)/2)
       x = 0.5
       lower = plt.cm.seismic(np.linspace(0, x, n-1))
       white = np.ones((1,4))
       upper = plt.cm.seismic(np.linspace(1-x, 1, n))
       colors = np.vstack((lower, white, upper))
       tmap = matplotlib.colors.LinearSegmentedColormap.from_list("tmap", colors)
    else:
       CN_LEV = 'pcolor'

    # Drawing settings
    cmap = tmap
    transform = ccrs.PlateCarree()
    if isinstance(CN_LEV, str) and CN_LEV == 'pcolor':
       pcol_kwargs = dict(cmap=cmap, vmin=vmin, vmax=vmax, transform=transform)
    else:
       pcol_kwargs = dict(cmap=cmap, vmin=vmin, vmax=vmax, extend=cbar_extend, transform=transform)
    cbar_kwargs = dict(orientation=cbar_hor)

    # Grid settings
    gl = ax.gridlines(draw_labels=True, x_inline=False, y_inline=False)
    gl.xlines = False
    gl.ylines = False
    gl.top_labels = False
    gl.bottom_labels = True 
    gl.right_labels = True
    gl.left_labels = False
    gl.xlabel_style = {'size': 30, 'color': 'k'}
    gl.ylabel_style = {'size': 30, 'color': 'k'}
    gl.rotate_labels=False
    gl.xlocator=ctk.LongitudeLocator(6)
    gl.ylocator=ctk.LatitudeLocator(4)
    gl.xformatter=ctk.LongitudeFormatter(zero_direction_label=False)
    gl.yformatter=ctk.LatitudeFormatter()

    # Plotting
    #var = var.where(var != 0, np.nan)
    #var = var.where(msk==1,np.nan)
    #print(var)
    #print(lon)
    #print(lat)
    #print(CN_LEV)
    var = np.ma.array(var, mask=msk)
    if isinstance(CN_LEV, str) and CN_LEV == 'pcolor':
       pcol = ax.pcolormesh(lon, lat, var, **pcol_kwargs)
    else:
       pcol = ax.contourf(lon, lat, var, levels=CN_LEV, **pcol_kwargs)
       #ax.contour(pcol, colors='k',linewidths=1.,transform=transform)
    if bathy is not None:
       if lon_bat is not None and lat_bat is not None:
          bcon = ax.contour(lon_bat, 
                            lat_bat, 
                            bathy, 
                            levels=cn_lev, 
                            #colors='orange', 
                            #linewidths=3.0,
                            colors='black',
                            linewidths=1., 
                            transform=transform)
       else:
          bcon = ax.contour(lon, lat,
                            bathy, 
                            levels=cn_lev, 
                            #colors='orange', 
                            #linewidths=3.0,
                            colors='black',
                            linewidths=1.0,
                            transform=transform)

    if ucur is not None and vcur is not None:
    
       stp = 2
       ucur = ucur.where(np.isfinite(var))
       vcur = vcur.where(np.isfinite(var))
       speed = np.sqrt(ucur**2 + vcur**2)
       speed = speed.where(np.isfinite(var))
       ucur = ucur.where(speed>0.05)
       vcur = vcur.where(speed>0.05)

       QV = ax.quiver(lon.values[::stp,::stp], lat.values[::stp,::stp], \
                      ucur.values[::stp,::stp], vcur.values[::stp,::stp], \
                      transform=transform, \
                      color='k', \
                      units='xy',\
                      angles='xy', \
                      #scale=1.,
                      scale=.5,
                      scale_units='inches')#,
                      #linewidth=0.01, 
                      #edgecolors='k')
       qk = plt.quiverkey(QV, 0.18, 0.75, 1, "1 Sv", 
                          labelpos = "S", 
                          coordinates='figure', 
                          fontproperties={'size': 40, 'weight': 'bold'},
                          color='w', 
                          labelcolor='w')
       qk.text.set_zorder(12)
       
    if nests is not None:
       for n in range(len(nests)):
           lim = nests[n]
           i0 = lim[0][0]
           i1 = lim[0][1]
           j0 = lim[1][0]
           j1 = lim[1][1]
           ax.plot(lon[j0:j1,i0], lat[j0:j1,i0], '-',color='k', linewidth=5, transform=transform, zorder=20)
           ax.plot(lon[j1,i0:i1], lat[j1,i0:i1], '-',color='k', linewidth=5, transform=transform, zorder=20)
           ax.plot(lon[j0:j1,i1], lat[j0:j1,i1], '-',color='k', linewidth=5, transform=transform, zorder=20)
           ax.plot(lon[j0,i0:i1], lat[j0,i0:i1], '-',color='k', linewidth=5, transform=transform, zorder=20)

    # External colorbar
    if isinstance(CN_LEV, str) and CN_LEV == 'pcolor': 
       DrawEdges = False
    else:
       DrawEdges = True
    if cbar_label != "":
       if ticks is not None:
          cb = plt.colorbar(pcol, ax=ax, ticks=ticks, orientation=cbar_hor, extend=cbar_extend, drawedges=DrawEdges, shrink=0.6, pad=0.05)
       else:
          cb = plt.colorbar(pcol, ax=ax, orientation=cbar_hor, extend=cbar_extend, drawedges=DrawEdges)
       cb.ax.tick_params(color='black', labelcolor=cmap_textcolor, labelsize=30, width=2, length=10, direction='out')
    cb.outline.set_edgecolor(cmap_textcolor)
    cb.set_label(label=cbar_label, size=30, color='black')
    #   cb.outline.set_color('black')
    #   cb.outline.set_linewidth(4)
    #   cb.dividers.set_color('black')
    #   cb.dividers.set_linewidth(4)

    #cb = plt.colorbar(pcol, **cbar_kwargs)
    #cb.set_label(label=cbar_label,size=40)
    #cb.ax.tick_params(labelsize=40)

    # Internal colorbar
    #if cbar_label != "":
    #   if cbar_hor == 'horizontal':
    #      cbaxes = inset_axes(ax, width="25%", height="2.5%", loc="upper center", borderpad=3)
    #   else:
    #      cbaxes = inset_axes(ax, width="3%", height="48%", loc=4, borderpad=2) 
    #   if ticks is not None:
    #      cb = plt.colorbar(pcol, cax=cbaxes, ticks=ticks, orientation=cbar_hor, extend=cbar_extend, drawedges=True)
    #   else:
    #      cb = plt.colorbar(pcol, cax=cbaxes, orientation=cbar_hor, extend=cbar_extend, drawedges=True)
    #   cb.ax.tick_params(color="black", labelcolor=cmap_textcolor, labelsize=18, width=2, length=10, 
    #                     direction='in')
    #   cb.outline.set_edgecolor(cmap_textcolor)
    #   cb.ax.set_title(cbar_label, fontsize=23, color=cmap_textcolor, y=1.2)

    ax.set_extent(map_lims, crs=ccrs.PlateCarree())

    print(f"Saving {fig_path}", end=": ")
    plt.savefig(fig_path+fig_name, bbox_inches="tight")
    print("done")
    plt.close()

def e3_to_dep(e3W, e3T):

    gdepT = xr.full_like(e3T, None, dtype=np.double).rename('gdepT')
    gdepW = xr.full_like(e3W, None, dtype=np.double).rename('gdepW')

    gdepW[{"z":0}] = 0.0
    gdepT[{"z":0}] = 0.5 * e3W[{"z":0}]
    for k in range(1, e3W.sizes["z"]):
        gdepW[{"z":k}] = gdepW[{"z":k-1}] + e3T[{"z":k-1}]
        gdepT[{"z":k}] = gdepT[{"z":k-1}] + e3W[{"z":k}]

    return tuple([gdepW, gdepT])

def compute_masks(ds_domain, merge=False):
    """
    Compute masks from domain_cfg Dataset.
    If merge=True, merge with the input dataset.
    Parameters
    ----------
    ds_domain: xr.Dataset
        domain_cfg datatset
    add: bool
        if True, merge with ds_domain
    Returns
    -------
    ds_mask: xr.Dataset
        dataset with masks
    """

    # Extract variables
    k = ds_domain["z"] + 1
    top_level = ds_domain["top_level"]
    bottom_level = ds_domain["bottom_level"]

    # Page 27 NEMO book.
    # I think there's a typo though.
    # It should be:
    #                  | 0 if k < top_level(i, j)
    # tmask(i, j, k) = | 1 if top_level(i, j) ≤ k ≤ bottom_level(i, j)
    #                  | 0 if k > bottom_level(i, j)
    tmask = xr.where(np.logical_or(k < top_level, k > bottom_level), 0, np.nan)
    tmask = xr.where(np.logical_and(bottom_level >= k, top_level <= k), 1, tmask)
    tmask = tmask.rename("tmask")

    tmask = tmask.transpose("z","y","x")

    # Need to shift and replace last row/colum with tmask
    # umask(i, j, k) = tmask(i, j, k) ∗ tmask(i + 1, j, k)
    umask = tmask.rolling(x=2).prod().shift(x=-1)
    umask = umask.where(umask.notnull(), tmask)
    umask = umask.rename("umask")

    # vmask(i, j, k) = tmask(i, j, k) ∗ tmask(i, j + 1, k)
    vmask = tmask.rolling(y=2).prod().shift(y=-1)
    vmask = vmask.where(vmask.notnull(), tmask)
    vmask = vmask.rename("vmask")

    # Return
    masks = xr.merge([tmask, umask, vmask])
    if merge:
        return xr.merge([ds_domain, masks])
    else:
        return masks

