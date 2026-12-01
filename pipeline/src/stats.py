import nibabel as nib
import pandas as pd
import numpy as np
import os
import re



REFERENCE_IDS = {
	'cortex': [3, 42],
	'brain': [
		0, # background
		4, 43, 5, 44, 14, 15, 24, 72, # ventricles & CSF
		31, 63, # choroid plexus
		30, 62, 80, 85, # vessels
		25, 57, 77, 78, 79 # lesions/hypointensities
	]
}

EXCLUDE_TARGET_IDS = [0, 16]



def load_reference_masks(fdata_seg):
	ref_masks = {} # might want to edit it in multiple lines
	ref_masks['cortex'] = np.isin(fdata_seg['aseg'], REFERENCE_IDS['cortex'])
	ref_masks['brain'] = np.isin(fdata_seg['aseg'], REFERENCE_IDS['brain'], invert=True)
	return ref_masks
	


def load_freesurfer_lut():
	freesurfer_home = os.environ.get('FREESURFER_HOME', '/usr/local/freesurfer')
	lut_path = os.path.join(freesurfer_home, 'FreeSurferColorLUT.txt')
	rows = []
	with open(lut_path, 'r', encoding='utf-8') as f:
		for line in f:
			# Strip inline comments and outer whitespace
			clean_line = line.split("#", 1)[0].strip()
			if not clean_line: continue
			parts = clean_line.split()
			# Keep ID, Label, and R, G, B, A (handling any spaces inside the Label name)
			if len(parts) >= 6:
				region_id = int(parts[0])
				label = " ".join(parts[1:-4])
				r, g, b, a = map(int, parts[-4:])
				rows.append((region_id, label, r, g, b, a))
	return pd.DataFrame(rows, columns=['ID', 'Label', *'RGBA']).set_index('ID')



def get_segmentation_filenames(row, reg_type):
	seg_2_fname = lambda x: os.path.join(row['dname_reg'], f'{reg_type}_{x}_2_pet.nii.gz')
	return {x: seg_2_fname(x) for x in ('aparc', 'aseg', 'stem')}



def calculate_suvrs(df_sessions, ref_names=REFERENCE_IDS.keys()):
	df_fs_lut = load_freesurfer_lut()
	dfs_suvr = {}
	for i, row in df_sessions.iterrows():
		if row['trans_to_use'] not in ['rigid', 'warp']:
			continue # need a valid transform type
		df_suvr = pd.DataFrame()
		# LOADING DATA
		fdata_pet = nib.load(row['fname_pet']).get_fdata()
		fnames_seg = get_segmentation_filenames(row, row['trans_to_use'])
		fdata_seg = {k: np.rint(nib.load(v).get_fdata()).astype(int) for k, v in fnames_seg.items()}
		ref_masks = load_reference_masks(fdata_seg)
		# CALCULATING SUVRS
		for fdata_seg_name in ('stem', 'aparc', 'aseg'):
			for fs_id in sorted(np.unique(fdata_seg[fdata_seg_name])):
				if fs_id in EXCLUDE_TARGET_IDS: continue
				if fs_id in df_suvr.index: continue
				roi_mask = (fdata_seg[fdata_seg_name] == fs_id)
				n_voxels = np.sum(roi_mask)
				roi_mean = fdata_pet[roi_mask].mean()
				suv = roi_mean / ((row['dose']/1000) / row['body_weight']) # (Bq/mL)/(kBq/kg) = g/mL = 1
				fs_label = df_fs_lut.loc[fs_id, 'Label']
				df_suvr.loc[fs_id, ['label', 'n_voxel', 'mean_pet', 'SUV']] = [fs_label, n_voxels, roi_mean, suv]
				for ref_name, ref_mask in ref_masks.items():
					ref_mean = fdata_pet[ref_mask].mean()
					df_suvr.loc[fs_id, f'SUVR_{ref_name}'] = roi_mean / ref_mean
		df_suvr = df_suvr.sort_index().reset_index(names='ID')
		dfs_suvr[f'{row["subid"]}_{row["sesid"]}'] = df_suvr
		df_sessions.loc[i, 'calculate_suvr'] = 1 # updating status file
	return dfs_suvr
