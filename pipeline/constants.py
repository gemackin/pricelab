DNAME_IN_DEF = '/vast/pricelab/Vik_PBR06/PBR06_MASTER/rawdata'
DNAME_OUT_DEF = '/vast/pricelab/projects/grace/pipeline/data'
DNAME_STAT_DEF = '/vast/pricelab/projects/grace/pipeline/data'
DNAME_FIG_DEF = '/vast/pricelab/projects/grace/pipeline/fig'

FNAME_DF_SESSIONS_BASE = 'pipeline_status.xlsx'
FNAME_DF_SUVR_BASE = 'pipeline_SUVRs.xlsx'
FNAME_DF_SUVR_FINAL_BASE = 'pipeline_SUVRs_final.xlsx'

FNAME_AFFINE_DEF = 'rigid_affine.txt'
FNAME_CPP_DEF = 'warp_cpp.nii.gz'

METADATA_COLS = 'subid sesid ignore fname_anat fname_pet dose body_weight'.split()
PIPELINE_COLS = 'dname_fs dname_reg trans_to_use'.split()
MODULES = 'do_reconall segment_stem qc_segment_mri register_mri qc_register_mri calculate_suvr'.split()
COLUMNS_DF_SESSIONS = METADATA_COLS + PIPELINE_COLS + MODULES
