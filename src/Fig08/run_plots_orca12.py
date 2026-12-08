import os
import glob

# Input settings -----------------------------------------------------------------

# a) plot obs or not
plot_obs = False

# b) model geometry
domf = '/data/users/diego.bruciaferri/Model_Config/GOSI/GOSI10_input_files/eORCA12/p3.0/domain_cfg_12_MEs_novf_4env_2930_r12_r16-r075-r040-r035-r030-r025-r020-r015_itr3-r010.nc'
      
batf = '/data/users/diego.bruciaferri/Model_Config/GOSI/GOSI10_input_files/eORCA12/MEs_novf/bathymetry.loc_area-nord_ovf_12.dep2930_sig2_stn9_itr4.MEs_novf_gosi10_12_4env_2930_r12_r16-r075-r040-r035-r030-r025-r020-r015_itr3-r010.nc'

res = "1/12" 

# c) main output directories
mod_dir = ['/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10p3_12/outputs/u-dn568/',
          ]

# d) output stems
Tfile = ['nemo_dn568o_average_20041201-20171201_grid_T.nc',  # GOSI10p3-12
        ]

exp_id = ['dn568']

# e) sections
sections = ["osnapT-annual"]#,"eel", "osnapE-annual","latrabjarg_climatology","pos503-5","ho2000"]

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
        

