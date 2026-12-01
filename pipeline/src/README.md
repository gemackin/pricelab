# Static PET SUVR Analysis Pipeline


## 1. What does this pipeline do?


The following modules are run (in order) with the following steps:


1. `do_reconall`
   i. Runs FreeSurfer `recon-all` command for each scan
2. `segment_stem`
   i. Runs FreeSurfer "" command for each scan
3. `qc_segment_mri`
   i. Opens up segmentations in FreeView and prompts user on whether it passes/fails
4. `register_mri`
   i. Rigid registration: Runs `reg_aladin` command to register T1 to PET space
   ii. Rigid resampling: Runs `reg_resample` command for aparc, aseg, and stem using `rigid_affine.txt`
   iii. F3D registration: Runs `reg_f3d` command to register T1 to PET space
   iv. F3D resampling: Runs `reg_resample` command for aparc, aseg, and stem using `warp_cpp.nii.gz`
5. `qc_register_mri`
   i. Opens up registrations in FreeView and prompts user on which type to use
6. `calculate_suvr`
   i. Calculates SUVs and SUVRs
   ii. Saves two spreadsheets: one in my format and one in the format to send to Vik's lab


## 2. How to run this pipeline?


The basic command for running all modules is `$ python main.py -i pipeline_status.xlsx --all`.


Any of the modules listed in section 1 can be toggled on/off individually with their respective command line arguments. Some examples are shown below:


Running **only** segmentation: `$ python main.py -i pipeline_status.xlsx --do_reconall --segment_stem`
Running everything **except** segmentation: `$ python main.py -i pipeline_status.xlsx --do_reconall --segment_stem --invert`


### 2.1. What if I don't have pipeline_status.xlsx?


To create the status excel file, run the following command: `$ python initialize.py -i /path/to/subject/directory/`.


This command will crawl through the directory and populate it with data on any sessions that have:
- An anatomical scan (can be DICOM or NIfTI)
- A PET scan (DICOM **must** be present; will be converted to NIfTI if NIfTI doesn't exist)
  - The DICOM header contains body weight information


You can then edit the outputted `pipeline_status.xlsx` file manually. Some examples of why you might do this are listed below:
- `ignore`: The script will automatically include all valid sessions, but you can exclude many from analysis with this column
- `dname_fs`/`do_reconall`/`segment_stem`: Edit these columns if you've previously run FreeSurfer segmentation on the scan


### 2.2. Command Line Arguments


- `-i` or `--input`: Input pipeline status spreadsheet
- `-o` or `--outdir`: Output directory for FreeSurfer and registration
- `-s` or `--statdir`: Output directory for status and SUVR spreadsheets
- `-g` or `--figdir`: Output directory for figures and plots
- Any of the modules listed in section 1 (prefixed with `--`)
- `-a` or `--all`: Runs all modules
- `-v` or `--invert`: Toggles all modules (swaps on and off)
- `-f` or `--force`: Runs the chosen modules regardless of whether or not they've been run before
  - By default, scans will skip any modules that have been run on them before
  - The following modules are immune and are forced anyways: `calculate_suvr`, `plot_suvr`


## 3. To-Do List


- Get metadata in `initialize.py` (this is done manually currently)
  - `dcmdump +P "0010,1030" pet/file.dcm` to get "PatientWeight" (body_weight, in kg)
  - Use the JSON to get "RadionuclideTotalDose" (dose, in Bq/mL)
- Add radar plots? I only have bar plots for now
- Dynamic selection of ROIs for plotting (not the same every time?)
