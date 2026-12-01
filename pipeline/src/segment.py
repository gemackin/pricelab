import os
from functools import partial



# Running terminal command mri_convert to convert .mgz to .nii
def convert_mgz_nii(*fname_mgz):
	fname_mgz = os.path.join(*fname_mgz)
	assert fname_mgz.endswith('.mgz')
	if not os.path.isfile(fname_mgz):
		raise FileNotFoundError(fname_mgz)
	fname_nii = fname_mgz[:-4] + '.nii'
	if not os.path.isfile(fname_nii):
		os.system(f'mri_convert {fname_mgz} {fname_nii}')
	if os.path.isfile(fname_mgz):
		pass # os.system(f'rm {fname_mgz}')
	return fname_nii



# Running terminal command recon-all for parcellation of MRI
def do_reconall(dname_fs, subid, fname_anat):
	os.makedirs(dname_fs, exist_ok=True) # creating directory
	cmd = 'recon-all -sd {d} -subject {s} -i {i} -all -parallel -openmp 8'
	os.system(cmd.format(d=dname_fs, s=subid, i=fname_anat))
	# Converting .mgz files to .nii
	dname_mri = os.path.join(dname_fs, subid, 'mri')
	convert_mgz_nii(dname_mri, 'aparc+aseg.mgz')
	convert_mgz_nii(dname_mri, 'aseg.mgz')
	convert_mgz_nii(dname_mri, 'orig.mgz') # not to be registered



# Running terminal command segment_subregions to segment the brainstem of the MRI
def do_segment_brainstem(dname_fs, subid):
	os.makedirs(dname_fs, exist_ok=True) # creating directory
	env_dname_fs = os.environ['SUBJECTS_DIR']
	os.environ['SUBJECTS_DIR'] = dname_fs
	os.system(f'segment_subregions brainstem --cross {subid}')
	os.environ['SUBJECTS_DIR'] = env_dname_fs
	# Converting the one relevant .mgz file to .nii
	convert_mgz_nii(dname_fs, subid,'mri', 'brainstemSsLabels.FSvoxelSpace.mgz')



def get_segment_filenames(dname_fs):
	pjoin_fs = partial(os.path.join, dname_fs, 'mri')
	files_to_segment = {'aparc':'aparc+aseg', 'aseg':'aseg', 'stem':'brainstemSsLabels.FSvoxelSpace'}
	files_to_segment = {k:pjoin_fs(f'{v}.nii') for k,v in files_to_segment.items()}
	return files_to_segment
