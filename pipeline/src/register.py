import os

from constants import FNAME_AFFINE_DEF, FNAME_CPP_DEF



# Running terminal command reg_resample for registration of segmentations to PET space
def do_resample(fname_ref, fname_tgt, fname_out, fname_aff, dname_out=None):
	if dname_out is not None:
		fname_out = os.path.join(dname_out, fname_out)
		fname_aff = os.path.join(dname_out, fname_aff)
	cmd = 'reg_resample -ref {r} -flo {t} -trans {a} -res {o} -inter 0 -pad 0'
	cmd = cmd.format(r=fname_ref, t=fname_tgt, a=fname_aff, o=fname_out)
	os.system(cmd)



# Running terminal command reg_aladin for linear registration of MRI to PET space
def do_reg_rigid(fname_ref, fname_tgt, fname_out, fname_aff=FNAME_AFFINE_DEF, dname_out=None):
	if dname_out is not None:
		fname_out = os.path.join(dname_out, fname_out)
		fname_aff = os.path.join(dname_out, fname_aff)
	cmd = 'reg_aladin -ref {r} -flo {t} -rigOnly -aff {a} -res {o}'
	cmd = cmd.format(r=fname_ref, t=fname_tgt, a=fname_aff, o=fname_out)
	os.system(cmd)
	return fname_out, fname_aff



# Running terminal command reg_f3d for nonlinear registration of MRI to PET space
def do_reg_nonlinear(fname_ref, fname_tgt, fname_out, fname_aff=FNAME_AFFINE_DEF, fname_cpp=FNAME_CPP_DEF, dname_out=None):
	if dname_out is not None:
		fname_out = os.path.join(dname_out, fname_out)
		fname_aff = os.path.join(dname_out, fname_aff)
		fname_cpp = os.path.join(dname_out, fname_cpp)
	cmd = 'reg_f3d -ref {r} -flo {t} -aff {a} -cpp {c} -res {o}'
	cmd = cmd.format(r=fname_ref, t=fname_tgt, a=fname_aff, c=fname_cpp, o=fname_out)
	os.system(cmd)
	return fname_out, fname_aff, fname_cpp



# Registers MRI and its segmentations to PET space (with both rigid and nonlinear registrations)
def do_registration_full(fname_pet, fname_anat, fnames_fs, dname_out):
	os.makedirs(dname_out, exist_ok=True) # creating directory
	fname_mr2pet_rig, fname_aff = do_reg_rigid(fname_pet, fname_anat, 'rigid_mr_2_pet.nii.gz', dname_out=dname_out)
	for name_fs, fname_fs in fnames_fs.items():
		fname_out = os.path.join(dname_out, f'rigid_{name_fs}_2_pet.nii.gz')
		do_resample(fname_pet, fname_fs, fname_out, fname_aff)
	fname_mr2pet_non, _, fname_cpp = do_reg_nonlinear(fname_pet, fname_anat, 'warp_mr_2_pet.nii.gz', fname_aff, dname_out=dname_out)
	for name_fs, fname_fs in fnames_fs.items():
		fname_out = os.path.join(dname_out, f'warp_{name_fs}_2_pet.nii.gz')
		do_resample(fname_pet, fname_fs, fname_out, fname_cpp)
