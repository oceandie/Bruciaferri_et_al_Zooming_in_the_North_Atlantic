import os
import glob

# Input settings -----------------------------------------------------------------

# a) plot obs or not
plot_obs = True

# b) model geometry
domf = '/data/users/diego.bruciaferri/Model_Config/GOSI/GOSI10_input_files/p3.0/domain_cfg_MEs_novf_4env_2930_r12_r16-r075-r040-r035_it2-r030.nc'
      
batf = '/data/users/diego.bruciaferri/Model_Config/GOSI/GOSI10_input_files/MEs_novf/025/test_bathy_dig_smooth/Diegos/edits_20241213/bathymetry.loc_area-nord_ovf_025.dep2930_sig1_stn9_itr1.MEs_novf_gosi10_025_4env_2930_r12_r16-r075-r040-r035_it2-r030.nc'

res = "1/4" 

# c) main output directories
mod_dir = ['/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10p3_025/outputs/u-dm257/',
           '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10-gs_r12/outputs/u-do946/',
           '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10-ls_r20/outputs/u-dt898/',
           '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10-gb_r20/outputs/loc_MEs/u-do240/',
           '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10na+/v2/outputs/u-ds686/'
          ]

# d) output stems
Tfile = ['nemo_dm257o_average_20041201-20171201_grid_T.nc',  # GOSI4
         'nemo_do946o_average_20041201-20171201_grid_T.nc',  # GOSI4.G12
         'nemo_dt898o_average_20041201-20171201_grid_T.nc',  # GOSI4.L20
         'nemo_do240o_average_20041201-20171201_grid_T.nc',  # GOSI4.M20
         'nemo_ds686o_average_20041201-20171201_grid_T.nc'   # GOSI4.na+
        ]

exp_id = ['dm257', 'do946', 'dt898', 'do240', 'ds686']

# e) sections
sections = ["osnapT-annual"] # "osnapW-annual","osnapE-annual","eel","osnapE-annual","latrabjarg_climatology","pos503-5","ho2000"]

for sec in sections: 

    if plot_obs: 
       cmd = "python plot_sec.py -obs " + sec
       os.system(cmd)

       for fld in ["Temperature", "Salinity", "Pot_Density"]:
           src = glob.glob("sec_"+fld+"*_contourf_maxdepth_*.png")[0]
           dst = sec+"_"+fld+"_sec.png"
           os.rename(src, dst)

    for exp in range(len(exp_id)):

        print(exp_id[exp])
        inpf = mod_dir[exp] + Tfile[exp]
        cmd = "python plot_sec.py -mes "+inpf+" -domcfg "+domf+" -locmsk "+batf+" -res "+res+" "+sec
        os.system(cmd)

        for fld in ["Temperature", "Salinity", "Pot_Density"]:
            src = glob.glob("sec_"+fld+"*_contourf_maxdepth_*.png")[0]
            dst = exp_id[exp]+"_"+sec+"_"+fld+"_sec.png"
            os.rename(src, dst)
