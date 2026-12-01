import os

from gmackin import cprint

from segment import get_segment_filenames
from sheets import save_status_spreadsheet



def open_freeview(fname_ref, *fnames_tgt, opacity=0.5, **ref_kws):
	ref_kws = ':'.join([f'{k}={v}' for k,v in ref_kws.items()])
	if ref_kws: fname_ref = f'{fname_ref}:{ref_kws}'
	fnames_tgt = [f'{f}:opacity={opacity}' for f in fnames_tgt]
	os.system(f'vglrun -d egl freeview {fname_ref} {" ".join(fnames_tgt)}')
	


def query_user_input(msg, inputs=('1 y yes','0 n no'), outputs=(1,0)):
	while True:
		cprint(f'$34m[INPUT] $0m$93m{msg}', end=' ')
		user_input = input().lower()
		for i, o in zip(inputs, outputs):
			i = i.split()
			if user_input in i or user_input[0] in i:
				return o
		print('Unexpected user input. Try again.')



# Opens up Freeview for the user to manually assess segmentation
def qc_segmentation(df_sessions):
	for i, row in df_sessions.iterrows():
		if row['qc_segment_mri'] == 1: continue
		subid_fs = f'{row["subid"]}_{row["sesid"]}'
		files_to_segment = get_segment_filenames(row['dname_fs'])
		open_freeview(row['fname_anat'], *files_to_segment.values(), opacity=0.3)
		valid = query_user_input(f'Validate {subid_fs} segmentation? $1m(Y/N)')
		df_sessions.loc[i, 'qc_segment_mri'] = valid
		save_status_spreadsheet(df_sessions)




# Opens up Freeview for the user to manually assess registration
# Adds new column "trans_to_use" to df_sessions
def qc_registration(df_sessions):
	fnames_mr2pet_base = ('rigid_mr_2_pet.nii.gz', 'warp_mr_2_pet.nii.gz')
	for i, row in df_sessions.iterrows():
		if row['qc_register_mri'] == 1: continue
		subid_fs = f'{row["subid"]}_{row["sesid"]}'
		fnames_mr2pet = [os.path.join(row['dname_reg'], f) for f in fnames_mr2pet_base]
		open_freeview(row['fname_pet'], *fnames_mr2pet, opacity=0.8, colormap='nih', grayscale='0,2500')
		user_input = query_user_input(f'Which {subid_fs} transform is valid? $1m(R/W/X)',
			('r rigid', 'w warp nonlinear', 'x none neither fail'), ('rigid', 'warp', 'none'))
		df_sessions.loc[i, 'qc_register_mri'] = int(user_input != 'none')
		df_sessions.loc[i, 'trans_to_use'] = user_input
		save_status_spreadsheet(df_sessions)
