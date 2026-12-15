# Bruciaferri_et_al_Zooming_in_the_North_Atlantic

This repository contains the code needed to reproduce the analysis presented in 

**Multi-scale ocean modelling with targeted two-way zooms and localised vertical coordinates: a North Atlantic demonstration** 

by *Diego Bruciaferri, Malcolm J. Roberts, Laura C. Jackson, Catherine
Guiavarc’h and Helene T. Hewitt*.

## Python environment

The scripts run in the conda environment described by `pyogcm.yml`:

```bash
conda env create -f pyogcm.yml
conda activate pyogcm
```

Two packages used by the scripts are not available from conda and must be
installed manually in the `pyogcm` environment:

| Package | Repository | Used by |
|---|---|---|
| `oceanmodes` | https://github.com/rabernat/oceanmodes | `src/Fig01/calc_rossby_radius.py` |
| `nsv` (nordic-seas-validation) | https://github.com/JMMP-Group/nordic-seas-validation | `src/Fig08/plot_sec.py`, `src/Fig15/*/utils.py` |

All their dependencies are already in `pyogcm`, so install them with
`--no-deps` to leave the pinned versions unchanged (commits tested with this
repository):

```bash
conda activate pyogcm
pip install --no-deps "git+https://github.com/rabernat/oceanmodes.git@5833009d15d2f79c7d93a8a3c3214b6b84cb3a3d"
pip install --no-deps "git+https://github.com/JMMP-Group/nordic-seas-validation.git@df980bf2c28f4d43b33141ecce90f00d96a587a6"
python -c "import oceanmodes, nsv"
```

## Input data

All the input files read by the scripts are archived on Zenodo as
`NAtl_zooms_data`, split into two records; both are needed:

| Record | Zip files | DOI |
|---|---|---|
| Grids and observations | `domains.zip`, `obs.zip` | to be added |
| Simulations | `simulations_<configuration>.zip` (one per configuration) | to be added |

Download all the zip files of both records and unzip them in the same
directory: every zip unpacks under `NAtl_zooms_data/`, so together they
recombine into a single tree:

```
NAtl_zooms_data/
├── domains/       AGRIF zoom grids (G12, L20, M20, NA+) and the GOSI4 mesh mask used by Fig. 12
├── obs/           observational products and their grids
└── simulations/   NEMO output, one folder per configuration and suite
```

Each record includes a `MANIFEST.tsv` listing, for every file, its path in
the tree, original path, size, md5 checksum, the figures that use it and how
it was processed. To keep the archive to a manageable size, the largest
files are reduced copies holding only what the scripts read: 3D fields not
used by any script are removed, and the 1/12° WOA13v2 salinity is stored as
its time mean (the only quantity the scripts use). The GOSI4 mesh mask and
the annual-mean salinity used by `src/Fig12/sal_hofm.py` are cut to the
analysis box (`y=900:1000, x=900:1000` of the eORCA025 grid), which is why that
script reads them without indexing. All other variables are unchanged, and the
files are compressed losslessly. The zoom grids in
`domains/` are archived complete, so they can also be used to set up
simulations.

Then set the environment variable `NATL_ZOOMS_DATA` to the root of that tree
before running any script, e.g.

```bash
export NATL_ZOOMS_DATA=/my/data/NAtl_zooms_data
```

Every script builds its input paths from this variable (in Python
`ROOT = os.environ["NATL_ZOOMS_DATA"]`, in the `run_plot.sh` scripts
`${NATL_ZOOMS_DATA}`).

### Files archived in other Zenodo records

Five grid files used by the scripts are not part of `NAtl_zooms_data` because
they are already archived in other Zenodo records. In the scripts they are
referenced as `/path/to/<archive name>/<file>`: download them from the records
below and replace `/path/to/` with the directory where you saved them.

| Archive name in the scripts | Zenodo record | Files |
|---|---|---|
| `zenodo_15625102` | https://zenodo.org/records/15625102 | `bathymetry.loc_area-nord_ovf_025.dep2930_sig1_stn9_itr1.nc`, `bathymetry.loc_area-nord_ovf_025.dep2930_sig1_stn9_itr1.MEs_novf_gosi10_025_4env_2930_r12_r16-r075-r040-r035_it2-r030.nc` |
| `zenodo_15634496` | https://zenodo.org/records/15634496 | `domain_cfg_MEs_novf_4env_2930_r12_r16-r075-r040-r035_it2-r030.nc` |
| `zenodo_15633874` | https://zenodo.org/records/15633874 | `bathymetry.loc_area-nord_ovf_12.dep2930_sig2_stn9_itr4.MEs_novf_gosi10_12_4env_2930_r12_r16-r075-r040-r035-r030-r025-r020-r015_itr3-r010.nc` |
| `zenodo_25010184` | https://zenodo.org/records/25010184 | `domain_cfg_12_MEs_novf_4env_2930_r12_r16-r075-r040-r035-r030-r025-r020-r015_itr3-r010.nc` |

For example, to point all of them at the same download directory:

```bash
grep -rl '/path/to/zenodo_' src | xargs sed -i 's#/path/to/zenodo_[A-Za-z0-9_]*/#/my/downloads/#g'
```

### Observations read at run time

The OSNAP section observations shown in Fig. 8 (`plot_obs = True` in
`src/Fig08/run_plots*.py`) are not in the archive: they are downloaded and
cached at run time by the `nsv` package.
