from netCDF4 import Dataset
import numpy as np
import os
import matplotlib.pyplot as plt
import glob
from matplotlib.lines import Line2D
import xarray as xr

dir_put = '/data/scratch/malcolm.roberts/{suite}/NHT'
colours = ['blue', 'red', 'green']
linetype = ['-','--',':','-.']
basins = ['Global', 'Atlantic']
basin = 1

#ht_types = ['total','adv','bolus','diff']
#ht_types_names = ['hfbasin_global', 'sophtadv', 'hfbasinpadv','hfbasinpmdiff']
#ht_types_plot = ['total','adv','bolus','diff']

ht_types = ['total','adv','diff']
ht_types_names = ['hfbasin_global', 'sophtadv', 'hfbasinpmdiff']
ht_types_plot = ['total','adv','diff']

#ht_types = ['total', 'overturn', 'gyre']
#ht_types_names = ['hfbasin_global', 'hfovovrt', 'hfovgyre']
#ht_types_plot = ['total', 'overturn', 'gyre']

def read_obs(basin, annual_data=False):
    obs = {}
    dir_in = '/data/users/malcolm.roberts/observations/NHT/'
    if basin == 0:
        obs_lat = np.arange(-89.5, 90, 1.0)
    elif basin == 1:
        obs_lat = np.arange(-33.5, 65., 1.0)

    if basin == 0:
        if annual_data:
            fname = os.path.join(dir_in, 'Fig_8a_2000_2016_monthly_ZonalSum_globe_0-2000m_ensemble_mean.txt')
        else:
            fname = os.path.join(dir_in, 'Fig_4a_2000_2016_monthly_ZonalSum_MeanAnnualCycle_globe_0-2000m_ensemble_mean.txt')
    elif basin == 1:
        if annual_data:
            fname = os.path.join(dir_in, 'Fig_12a_2000_2016_monthly_ZonalSum_AtlanticArctic_0-2000m_ensemble_mean.txt')
        else:
            fname = os.path.join(dir_in, 'Fig_4c_2000_2016_monthly_ZonalSum_MeanAnnualCycle_AtlanticArctic_0-2000m_ensemble_mean.txt')

    if annual_data:
        data = np.genfromtxt(fname, skip_header=2, comments='y', missing_values='MMM')
        print('data ',data.shape)
        nlats = len(obs_lat)
        nyears = 16
        print('obs_lat ',len(obs_lat))
        mht_atl_obs = np.zeros((nlats, 12, nyears), dtype=np.float32)
        for year in range(nyears):
            mht_atl_obs[:,:,year] = data[nlats*year:nlats*(year+1),:]
            print('mht_obs ',mht_atl_obs)
            mht_atl_obs_yr = np.mean(mht_atl_obs, axis=1)
            mht_atl_obs_mean = np.mean(mht_atl_obs_yr, axis=1)
            print('obs mean ', mht_atl_obs_mean.shape)

    else:
        data = np.genfromtxt(fname, skip_header=1, missing_values='MMM')
        print('data ',data.shape)
        obs_lat = data[:,0]
        nlats = len(obs_lat)
        print('obs_lat ',len(obs_lat))
        mht_atl_obs = np.zeros((nlats, 12), dtype=np.float32)
        mht_atl_obs[:,:] = data[:,1:-1]
        print('mht_obs ',mht_atl_obs)
        mht_atl_obs_mean = np.mean(mht_atl_obs, axis=1)
        print('obs mean ', mht_atl_obs_mean.shape)
    return mht_atl_obs_mean, obs_lat
    
def read_obs_gfdl(basin):
    fname = '/home/users/malcolm.roberts/workspace/tenten/variability/heat_transport/Fig06/Trenberth2019_transports.nc'
    ds = xr.open_dataset(fname)
    if basin == 0:
        t19_transport = ds['ocean_transport']
    elif basin == 1:
        t19_transport = ds['atlantic_transport']

    fname = '/home/users/malcolm.roberts/workspace/tenten/variability/heat_transport/Fig06/Trenberth_and_Caron_Heat_Transport.nc'
    ds = xr.open_dataset(fname)
    if basin == 0:
        t01_transport = ds['OTn']
    elif basin == 1:
        t01_transport = ds['ATLn']
        
    return t01_transport, t19_transport
    
def read_observed_httrans(basin):
    '''
    return observed heat transport values
    '''
    # previous values from old sources
#    x_val = [-30, -27, -20, -12, -11, 11, 14, 24, 37, 48, 55]
#    y_val = [0.29, 0.48, 0.52,0.5, 0.6, 1.1, 1.22, 1.2, 1., 0.65,0.3]
#    y_err = [0.24, 0.3, 0.22, 0.25, 0.3, 0.25, 0.3, 0.3, 0.25, 0.25, 0.25]
    # Ganachaud and Wunsch numbers
    if basin == 1:
        x_val = [47., 24., 7.5, -4.5, -11., -19., -30., -45.]
        y_val = [0.6, 1.27, 1.26, 1.0, 0.9, 0.77, 0.35, 0.66]
        y_err = [0.09, 0.15, 0.31, 0.55, 0.4, 0.2, 0.15, 0.12]
    elif basin == 0:
        x_val = [47.0, 24.0, -19.0, -30.0]
        y_val = [0.6, 1.8, -0.8, -0.6]
        y_err = [0.1, 0.3, 0.6, 0.3]
    elif  basin == 2:
        x_val = [47.0, 24.0, -18.0, -30.0]
        y_val = [0.0, 0.52, -1.6, -0.9]
        y_err = [0.05, 0.2, 0.6, 0.3]
    else:
        x_val = []
        y_val = []
        y_err = []
    return x_val, y_val, y_err

def read_obs_calafat():
    fname = '/data/users/malcolm.roberts/observations/NHT/Bayesian_estimates_Atlantic_MHT.nc'
    ds = xr.open_dataset(fname)
    ht = ds['mht']
    lat = ds['latitude']
    print('calafat ',ht)
    print('lat ',lat.values)
    print('ht ',ht.values[:,1,0])
    ht_mean = np.nanmean(ht.values, axis=1)
    ht_std = np.nanstd(ht.values, axis=1)
    print('mean ',ht_mean)
    print('std ',ht_std)
    return ht_mean, ht_std, lat
   
def calculate_ht_transport_diaptr(suites):
    '''
    Simply get different components of Atlantic heat transport from diaptr file
    '''
    diaptr = {}

    #mht_obs, mht_obs_lat = read_obs(basin)
    t01_data, t19_data = read_obs_gfdl(basin)

    obs_calafat, obs_calafat_std, cal_lat = read_obs_calafat()
    
    ht = {}
    ht_mean = {}
    ht_std = {}
    for suite in suites:
        ht[suite] = {}
        ht_mean[suite] = {}
        ht_std[suite] = {}
        directory_diaptr = dir_put.format(suite=suite)
        runid = suite[2:]
        search = os.path.join(directory_diaptr, 'nemo_*diaptr.nc')
        files = sorted(glob.glob(search))
        ds = xr.open_mfdataset(files).drop_vars(['time_centered'])

        for ht_type, var_name in zip(ht_types, \
                                     ht_types_names):
            ht[suite][ht_type] = ds[var_name]
            ht_mean[suite][ht_type] = ht[suite][ht_type].mean(dim='time_counter')
            ht_std[suite][ht_type] = ht[suite][ht_type].std(dim='time_counter')

    #fig = plt.figure(figsize=[8,8],dpi=150)
    #    plt.plot(ht_mean[suite]['total'].coords['nav_lat'].values[:-1], ht_mean[suite]['total'].values[0, :-1, 0], linetype[isu], label = suite)

    fig = plt.figure(figsize=[10,6],dpi=150)
    for ih, ht_t in enumerate(ht_types):
        for isu, suite in enumerate(suites):
            if ih == 0:
                plt.plot(ht_mean[suite][ht_t].coords['nav_lat'].values[:-1], ht_mean[suite][ht_t].values[basin, :-1, 0], linetype[ih], label = suite+'_'+ht_t, c=colours[isu], linewidth=2)
            else:
                plt.plot(ht_mean[suite][ht_t].coords['nav_lat'].values[:-1], ht_mean[suite][ht_t].values[basin, :-1, 0], linetype[ih], c=colours[isu], linewidth=2)
            lower_bound = ht_mean[suite][ht_t].values[basin, :-1, 0] - ht_std[suite][ht_t].values[basin, :-1, 0]
            upper_bound = ht_mean[suite][ht_t].values[basin, :-1, 0] + ht_std[suite][ht_t].values[basin, :-1, 0]
            #plt.plot(ht_mean[suite][ht_t].coords['nav_lat'].values[:-1], lower_bound, linetype[ih], c=colours[isu], linewidth=1)
            #plt.plot(ht_mean[suite][ht_t].coords['nav_lat'].values[:-1], upper_bound, linetype[ih], c=colours[isu], linewidth=1)
        #plt.plot(diaptr_lat, diaptr['sophtadv']+diaptr['hfbasinpmdiff'], ':', label = var_name)
        #plt.title(suite)
        x_val, y_val, y_err = read_observed_httrans(basin)
        plt.errorbar(x_val, y_val, yerr = y_err, fmt = '^', color = 'gray', ecolor = 'gray', ms=4, zorder=10, label='G&W')

    #plt.plot(mht_obs_lat, mht_obs, linewidth=2, c='black')
    plt.plot(t01_data.coords['ylat'].values, t01_data.values, '-.', c='black', linewidth=2, label='Trenberth-2001')
    plt.plot(t19_data.coords['lat'].values, t19_data.values, c='black', linewidth=2, label='Trenberth-2019')

    plt.plot(cal_lat.values[1:], obs_calafat[1:,0], c='silver', linewidth=2, label='Calafat')
    plt.errorbar(cal_lat.values[1:], obs_calafat[1:,0], yerr = obs_calafat_std[1:, 0], fmt = 'o', color = 'silver', ecolor = 'silver', ms=4, zorder=10, label='Calafat')

    #lines = plt.gca().get_lines()
    #include = [0,1]
    #legend1 = plt.legend([lines[0] ,['LL', 'MM', 'HH', ], loc=1)
    #legend2 = plt.legend([lines[i] for i in [2,3]],['manual label 3','manual label 4'], loc=4)
    #plt.gca().add_artist(legend1)

    plt.title('Northward heat transport, '+basins[basin])

    labels = ['LL', 'MM', 'HH', 'Trenberth-2001', 'Trenberth-2019', 'G&W', 'Calafat']
    colours_all = ['blue', 'red', 'green', 'black', 'black', 'gray', 'silver']
    linestyles = ['-', '-', '-', '-.', '-', '-', '-']
    psyms = ['', '', '', '', '', '^', '']
    lines = []
    for ic, c in enumerate(colours_all):
        lines.append(Line2D([0], [0], color=c, linestyle=linestyles[ic], linewidth=2, marker=psyms[ic]))
    legend = plt.legend(lines, labels, loc='upper right', fontsize='small')

    labels1 = ht_types_plot
    lines1 = []
    for il, l in enumerate(linetype):
        lines1.append(Line2D([0], [0], color='blue', linestyle=l, linewidth=2))
    legend1 = plt.legend(lines1, labels1, loc='center right', fontsize='small')
    plt.gca().add_artist(legend)

    if basin == 1:
        plt.ylim([-0.3, 1.4])
        plt.xlim([-30, 90])
    elif basin == 0:
        plt.ylim([-2.0, 2.0])
        plt.xlim([-90, 90])

    plt.grid()
    plt.xlabel('Latitude')
    plt.ylabel('Peta Watts')
    #plt.legend(loc='upper right', fontsize='small')
    plt.savefig('./mht_eerie_runs_'+basins[basin]+'.png')
    plt.show()

    #plt.plot(diaptr_lat, diaptr_mean['hfbasin_global'] / float(iy), '-', label = 'hfbasin_global')
    #plt.plot(diaptr_lat, diaptr_mean['sophtadv'] / float(iy), '--', label = 'sophtadv')
    #plt.plot(diaptr_lat, diaptr_mean['hfbasinpadv'] / float(iy), ':', label = 'hfbasinpadv')
    #plt.plot(diaptr_lat, diaptr_mean['hfbasinpmdiff'] / float(iy), ':', label = 'hfbasinpmdiff')
    #plt.plot(diaptr_lat, (diaptr_mean['sophtadv']+diaptr_mean['hfbasinpmdiff']) / float(iy), ':', label = 'Avd+diff')
    #plt.plot(diaptr_lat, (diaptr_mean['sophtadv']-diaptr_mean['hfbasinpadv']) / float(iy), ':', label = 'Avd-GM')
    #plt.legend()
    #plt.show()

def get_ocean_data(suiteid, dir_put, years, get_all=False):
    '''
    Retrieve data from MASS if necessary
    '''
    if not os.path.exists(dir_put):
        os.makedirs(dir_put)
    runid = suiteid[2:]

    for year in years:
        #file_match = 'nemo_'+runid+'o_1y_'+str(year)+'*_grid-[TUV].nc'
        #file_paths = glob.glob(os.path.join(dir_put, file_match))
        #if len(file_paths) != 3:
        #    cmd = 'moo get -i moose:/crum/'+suiteid+'/ony.nc.file/'+file_match+' '+dir_put
        #    os.system(cmd)
        file_match = 'nemo_'+runid+'o_1y_'+str(year)+'*_diaptr.nc'
        file_paths = glob.glob(os.path.join(dir_put, file_match))
        if len(file_paths) != 1:
            cmd = 'moo get -i moose:/crum/'+suiteid+'/ony.nc.file/'+file_match+' '+dir_put
            os.system(cmd)

if __name__ == '__main__':
    years = np.arange(1950, 2015)
    suites = ['u-da156', 'u-dc396', 'u-di356']
    for suite in suites:
        dir_out = dir_put.format(suite=suite)
        #get_ocean_data(suite, dir_out, years)

    calculate_ht_transport_diaptr(suites)
