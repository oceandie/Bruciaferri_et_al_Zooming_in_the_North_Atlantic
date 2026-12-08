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
import matplotlib.path as mpath
import matplotlib.colors as colors
import xarray as xr
from xnemogcm import open_domain_cfg, open_nemo
import cartopy.crs as ccrs
from cartopy.mpl.gridliner import LATITUDE_FORMATTER, LONGITUDE_FORMATTER
import cartopy.mpl.ticker as ctk
import cartopy.feature as feature
import cmocean

def plot_2vars(fig_name, fig_path, lon1, lat1, var1, lon2, lat2, var2, proj, colmap, vmin, vmax, vstp, \
               cbar_extend, cbar_label, cbar_hor, map_lims, ticks=None, cn_lev=None, land=None, \
               cmap_textcolor='w', bathy=None, lon_bat=None, lat_bat=None):

    fig = plt.figure(figsize=(20,20), dpi=100)
    spec = gridspec.GridSpec(ncols=1, nrows=1, figure=fig)

    ax = fig.add_subplot(spec[:1], projection=proj)

    ax.coastlines(color='black', linestyle='-', linewidth=5 , alpha=1, zorder=20)
    if land is not None:
       ax.add_feature(feature.LAND, color=land,edgecolor=land) #,zorder=10)
    else:
       ax.add_feature(feature.LAND, color='gray',edgecolor='black', zorder=50)

    if isinstance(vstp, list):
       CN_LEV = vstp
    elif vstp != 'pcolor':
       CN_LEV = np.arange(vmin, vmax, vstp)
    else:
       CN_LEV = 'pcolor'

    # Drawing settings
    cmap = colmap #cmocean.cm.haline
    transform = ccrs.PlateCarree()
    if isinstance(CN_LEV, str) and CN_LEV == 'pcolor':
       pcol_kwargs = dict(cmap=cmap, vmin=vmin, vmax=vmax, transform=transform, zorder=15)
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
    var1 = var1.where(var1 != 0, np.nan)
    var2 = var2.where(var2 != 0, np.nan)

    if cn_lev is not None:
       #cn_col = ('gold', 'orange', 'red')
       cn_col = ('magenta', 'white', 'silver', 'grey')
       cs = ax.contour(lon1, lat1, var1, levels=cn_lev,
                       linewidths=13,
                       colors='black',
                       transform=transform,
                       zorder=20)
       cs = ax.contour(lon1, lat1, var1, levels=cn_lev, 
                       linewidths=10,
                       colors=cn_col,
                       transform=transform,
                       zorder=22)
       cb = ax.clabel(cs, colors=['black'], inline=0, inline_spacing=-10, fmt=' {:.0f} '.format, fontsize=25)
       [txt.set_bbox(dict(boxstyle='square,pad=0',fc='w')) for txt in cb]

    if isinstance(CN_LEV, str) and CN_LEV == 'pcolor':
       pcol = ax.pcolormesh(lon2, lat2, var2, **pcol_kwargs)
    else:
       if not isinstance(cmap, str):
          norm = colors.BoundaryNorm(CN_LEV, cmap.N, clip=True)
          pcol = ax.contourf(lon2, lat2, var2, levels=CN_LEV, norm=norm, **pcol_kwargs)
       else:
          pcol = ax.contourf(lon2, lat2, var2, levels=CN_LEV, **pcol_kwargs)

    if bathy is not None:
       ax.contour(lon_bat, lat_bat, bathy,
                   levels=[1000,2000,3000],
                   linewidths=2,
                   colors='black',
                   transform=transform)

    # Internal colorbar
    if cbar_label != "":
       if cbar_hor == 'horizontal':
          cbaxes = inset_axes(ax, width="35%", height="3%", loc='upper right', borderpad=4)
       else:
          cbaxes = inset_axes(ax, width="3%", height="48%", loc=4, borderpad=2) 
       if ticks is not None:
          cb = plt.colorbar(pcol, cax=cbaxes, ticks=ticks, orientation=cbar_hor, extend=cbar_extend)
       else:
          cb = plt.colorbar(pcol, cax=cbaxes, orientation=cbar_hor, extend=cbar_extend)
       cb.ax.tick_params(color=cmap_textcolor, labelcolor=cmap_textcolor, labelsize=30, width=4, length=10, 
                         direction='in')
       cb.outline.set_edgecolor(cmap_textcolor)
       cb.ax.set_title(cbar_label, fontsize=30, color=cmap_textcolor, y=1.2)

    ax.set_extent(map_lims, crs=ccrs.PlateCarree())

    print(f"Saving {fig_path}", end=": ")
    plt.savefig(fig_path+fig_name, bbox_inches="tight")
    print("done")
    plt.close()

def plot_var(fig_name, fig_path, lon, lat, var, proj, colmap, vmin, vmax, vstp, cbar_extend, cbar_label, cbar_hor, map_lims, ticks=None, land=None, cmap_textcolor='w', bathy=None, lon_bat=None, lat_bat=None):

    fig = plt.figure(figsize=(20,20))#, dpi=100)
    spec = gridspec.GridSpec(ncols=1, nrows=1, figure=fig)

    ax = fig.add_subplot(spec[:1], projection=proj)

    ax.coastlines(color='black', linestyle='-', linewidth=5 , alpha=1, zorder=20)
    if land is not None:
       ax.add_feature(feature.LAND, color=land,edgecolor=land) #,zorder=10)
    else:
       ax.add_feature(feature.LAND, color='gray',edgecolor='black', zorder=50)

    if isinstance(vstp, list):
       CN_LEV = vstp
    elif vstp != 'pcolor':
       CN_LEV = np.arange(vmin, vmax, vstp)
    else:
       CN_LEV = 'pcolor'

    # Drawing settings
    cmap = colmap
    transform = ccrs.PlateCarree()
    if isinstance(CN_LEV, str) and CN_LEV == 'pcolor':
       pcol_kwargs = dict(cmap=cmap, vmin=vmin, vmax=vmax, transform=transform, zorder=15)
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
    var = var.where(var != 0, np.nan)

    if isinstance(CN_LEV, str) and CN_LEV == 'pcolor':
       pcol = ax.pcolormesh(lon, lat, var, **pcol_kwargs)
    else:
       if not isinstance(cmap, str):
          norm = colors.BoundaryNorm(CN_LEV, cmap.N, clip=True)
          pcol = ax.contourf(lon, lat, var, levels=CN_LEV, norm=norm, **pcol_kwargs)
       else:
          pcol = ax.contourf(lon, lat, var, levels=CN_LEV, **pcol_kwargs)

    if bathy is not None:
       ax.contour(lon_bat, lat_bat, bathy, 
                   levels=[1000,2000,3000],
                   linewidths=2,
                   colors='black',
                   transform=transform)

    # External colorbar
    if isinstance(CN_LEV, str) and CN_LEV == 'pcolor':
       DrawEdges = False
    else:
       DrawEdges = True
    if cbar_label != "":
       if ticks is not None:
          cb = plt.colorbar(pcol,
                            ax=ax,
                            ticks=ticks,
                            orientation=cbar_hor,
                            extend=cbar_extend,
                            drawedges=DrawEdges,
                            shrink=0.6,
                            pad=0.05
                           )
       else:
          cb = plt.colorbar(pcol,
                            ax=ax,
                            orientation=cbar_hor,
                            extend=cbar_extend,
                            drawedges=DrawEdges)
       cb.ax.tick_params(color='black',
                         labelcolor=cmap_textcolor,
                         labelsize=30,
                         width=2,
                         length=10,
                         direction='out'
                        )
    cb.outline.set_edgecolor(cmap_textcolor)
    cb.set_label(label=cbar_label, size=30, color='black')

    # Internal colorbar
    #if cbar_label != "":
    #   if cbar_hor == 'horizontal':
    #      cbaxes = inset_axes(ax, width="20%", height="2%", loc='upper left', borderpad=4)
    #   else:
    #      cbaxes = inset_axes(ax, width="3%", height="48%", loc=4, borderpad=2)
    #   if ticks is not None:
    #      cb = plt.colorbar(pcol, cax=cbaxes, ticks=ticks, orientation=cbar_hor, extend=cbar_extend)
    #   else:
    #      cb = plt.colorbar(pcol, cax=cbaxes, orientation=cbar_hor, extend=cbar_extend)
    #   cb.ax.tick_params(color=cmap_textcolor, labelcolor=cmap_textcolor, labelsize=22, width=4, length=10,
    #                     direction='in')
    #   cb.outline.set_edgecolor(cmap_textcolor)
    #   cb.ax.set_title(cbar_label, fontsize=22, color=cmap_textcolor, y=1.2)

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

