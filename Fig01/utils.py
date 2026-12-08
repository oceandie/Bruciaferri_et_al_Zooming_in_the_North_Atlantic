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
import xarray as xr
from xnemogcm import open_domain_cfg, open_nemo
import cartopy.crs as ccrs
from cartopy.mpl.gridliner import LATITUDE_FORMATTER, LONGITUDE_FORMATTER
import cartopy.feature as feature
import cmocean

def plot_rh(fig_name, fig_path, lon, lat, var, bat, proj, colmap, vmin, vmax, cbar_extend, cbar_label, cbar_hor, map_lims,
            nests=None, nests_col=None, mes_ovf=None, s2z_ovf=None):

    fig = plt.figure(figsize=(20,20), dpi=100)
    spec = gridspec.GridSpec(ncols=1, nrows=1, figure=fig)

    ax = fig.add_subplot(spec[:1], projection=proj)
    ax.set_facecolor('silver')

    #ax.coastlines(color='black', linestyle='-', alpha=1)
    msk = xr.where(bat >= 500,0,1)
    land_col = 'gray'
    ax.add_feature(feature.LAND.with_scale('50m'), color=land_col, edgecolor='black', zorder=10)
    ax.add_feature(feature.COASTLINE.with_scale('50m'), color='black',zorder=10)

    # Drawing settings
    cmap = colmap
    transform = ccrs.PlateCarree()
    pcol_kwargs = dict(cmap=cmap, vmin=vmin, vmax=vmax, extend=cbar_extend, transform=transform, zorder=6)
    cbar_kwargs = dict(extend=cbar_extend, orientation=cbar_hor)

    # Plotting
    var = np.ma.array(var, mask=msk)
    pcol = ax.contourf(lon, lat, var, levels=[2,3,4,5,6,7], **pcol_kwargs)
    ax.contour(lon, lat, var, levels=[2,3,4,5,6,7], colors = 'k', transform=transform, zorder=7)
    bcon = ax.contour(lon, lat, bat, levels=[500.], colors='k', linewidths=3, transform=transform, zorder=9)

    if nests is not None:
       for n in range(len(nests)):
           lim = nests[n]
           col = nests_col[n]
           i0 = lim[0][0]
           i1 = lim[0][1]
           j0 = lim[1][0]
           j1 = lim[1][1]
           ax.plot(lon[j0:j1,i0], lat[j0:j1,i0], '-',color=col, linewidth=7, transform=transform, zorder=20)
           ax.plot(lon[j1,i0:i1], lat[j1,i0:i1], '-',color=col, linewidth=7, transform=transform, zorder=20)
           ax.plot(lon[j0:j1,i1], lat[j0:j1,i1], '-',color=col, linewidth=7, transform=transform, zorder=20)
           ax.plot(lon[j0,i0:i1], lat[j0,i0:i1], '-',color=col, linewidth=7, transform=transform, zorder=20)

    if mes_ovf is not None: 
       ax.pcolormesh(lon, lat, mes_ovf, cmap='autumn', transform=transform, zorder=11,alpha=0.5)
    if s2z_ovf is not None:
       ax.pcolormesh(lon, lat, s2z_ovf, cmap='winter_r', transform=transform, zorder=10,alpha=0.5)

    cb = plt.colorbar(pcol, **cbar_kwargs)
    cb.set_label(label=cbar_label,size=40)
    cb.ax.tick_params(labelsize=30)
    ax.set_extent(map_lims)
    print(f"Saving {fig_path}", end=": ")
    plt.savefig(fig_path+fig_name, bbox_inches="tight")
    print("done")
    plt.close()

def plot_rd(fig_name, fig_path, lon, lat, var, bat, proj, colmap, vmin, vmax, cbar_extend, cbar_label, cbar_hor, map_lims):

    fig = plt.figure(figsize=(20,20), dpi=100)
    spec = gridspec.GridSpec(ncols=1, nrows=1, figure=fig)

    ax = fig.add_subplot(spec[:1], projection=proj)
    ax.coastlines()
    ax.add_feature(feature.LAND, color='gray',edgecolor='black',zorder=10)

    # Drawing settings
    cmap = colmap
    transform = ccrs.PlateCarree()
    pcol_kwargs = dict(cmap=cmap, vmin=vmin, vmax=vmax, extend=cbar_extend, transform=transform)
    #pcol_kwargs = dict(cmap=cmap, vmin=vmin, vmax=vmax, transform=transform)
    cbar_kwargs = dict(extend=cbar_extend, orientation=cbar_hor)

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

    # Plotting
    var = var.where(np.isfinite(var), -1)
    cn_lev = np.arange(vmin,vmax,5)
    pcol = ax.contourf(lon, lat, var, levels=cn_lev, **pcol_kwargs)
    ax.contour(lon, lat, var, levels=cn_lev, colors = 'k', transform=transform)
    #pcol = ax.pcolormesh(lon, lat, var, **pcol_kwargs)
    bcon = ax.contour(lon, lat, bat, levels=[500.], colors='k', linewidths=4, transform=transform)
    bcon = ax.contour(lon, lat, bat, levels=[500.], colors='deepskyblue', linewidths=2, transform=transform)

    cbaxes = inset_axes(ax, width="100%", height="100%", loc='lower left', bbox_to_anchor=(.18,.04,0.4,0.03), bbox_transform=ax.transAxes)
    cb = plt.colorbar(pcol, cax=cbaxes, drawedges=True, **cbar_kwargs)
    cb.ax.tick_params(color='k', labelcolor='w', labelsize=27)
    cb.outline.set_color('k')
    cb.outline.set_linewidth(2)
    cb.dividers.set_color('k')
    cb.dividers.set_linewidth(2)
    cb.ax.set_title(label=cbar_label,size=30, color='w')

    ax.set_extent(map_lims)
    print(f"Saving {fig_path}", end=": ")
    plt.savefig(fig_path+fig_name, bbox_inches="tight")
    print("done")
    plt.close()
