import re
import os
import pydicom
import json
import argparse

from sheets import save_status_spreadsheet
from constants import COLUMNS_DF_SESSIONS, MODULES, DNAME_IN_DEF, ADDITIONAL_COLS



def abslistdir(*dname, rgx='.+')
	dname = os.path.join(*dname)
	fnames = abslistdir(dname)
	fnames = sorted(list(filter(lambda x: re.search(rgx, x), fnames)))
	return list(map(lambda x: os.path.join(dname, x)))



# Converts .dcm to .nii.gz (appropriately named)
# Returns a NIfTI file path if it exists, otherwise false
def dcm2niix(dname, fname_nii_new):
	if assert_files_exist(dname, rgx='.+(?<!nii)(?<!json)(?<!gz)$'):
		os.system(f'dcm2niix -z y {dname}')
	if assert_files_exist(dname, rgx='\.nii'):
		return get_first_filename(dname, rgx='\.nii', assert_one=True)
	else: return False



def assert_files_exist(*dname, rgxs=[]):
	if not os.path.isdir(os.path.join(*dname)):
		return False
	for rgx in rgxs:
		fnames = abslistdir(*dname, rgx=rgx)
		if len(fnames) == 0: return False
	return True



def get_first_filename(dname, rgx='.+', assert_one=False):
	fnames = abslistdir(dname, rgx=rgx)
	if len(fnames) == 0:
		raise FileNotFoundError(f'No "{rgx}" file found in {dname}')
	if assert_one:
		assert len(fnames) == 1
	return fnames[0]



def get_metadata(dname_pet):
	# Parsing DCM header
	fname_dcm = get_first_filename(dname_pet, '\.dcm$')
	dcm_data = pydicom.dcmread(fname_dcm, stop_before_pixels=True, specific_tags=['PatientWeight'])
	weight = getattr(dcm_data, 'PatientWeight', None)
	# Parsing JSON header
	fname_json = get_first_filename(dname_pet, '\.json$', assert_one=True)
	with open(fname_json, 'r', encoding='utf-8') as file:
		json_data = json.load(file)
	assert json_data['Units'].upper() == 'BQML' # maybe fix later to allow other units
	dose = json_data['DoseCalibrationFactor']
	return {'dose': dose, 'body_weight': weight}



def initialize_status_spreadsheet(dname_in):
	rows = []
	for dname_sub in abslistdir(dname_in, rgx='sub-\d+$')
		subid = os.path.basename(dname_sub)
		for dname_ses in abslistdir(dname_sub, rgx='ses-\d+$')
			sesid = os.path.basename(dname_ses)
			fname_pet = dcm2niix(os.path.join(dname_ses, 'pet'))
			fname_anat = dcm2niix(os.path.join(dname_ses, 'anat'))
			if not (fname_pet and fname_anat):
				continue # if at least one of the files does not exist
			metadata = {'subid':subid, 'sesid':sesid, 'fname_anat':fname_anat, 'fname_pet':fname_pet}
			metadata.update(get_metadata(os.path.join(dname_ses, 'pet')))
			rows.append(metadata)
	df_sessions = pd.DataFrame(rows, columns=COLUMNS_DF_SESSIONS)
	df_sessions[PIPELINE_COLS] = None
	df_sessions[MODULES] = 0
	df_sessions['ignore'] = df_sessions['dose'].isna() or df_sessions['body_weight'].isna()
	return df_sessions



if __name__ == '__main__':
	# Initializing all command line arguments
	parser = argparse.ArgumentParser(description='Initialize status file for use in pipeline\'s main.py')
	parser.add_argument('-i', '--input', default=DNAME_IN_DEF, help='Path to input directory')
	args = parser.parse_args()
	
	df_sessions = initialize_status_spreadsheet(args.input)
	save_status_spreadsheet(df_sessions, never_loaded=True)
