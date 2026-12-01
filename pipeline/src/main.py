import os
import argparse
import pandas as pd

from gmackin import tprint

from segment import do_reconall, do_segment_brainstem, get_segment_filenames
from register import do_registration_full
from qc import qc_segmentation, qc_registration
from stats import calculate_suvrs
from sheets import load_status_spreadsheet, save_status_spreadsheet, save_suvr_spreadsheet
from validate import validate_pipeline_status
from plot import plot_bar, plot_bihemi, TARGET_NAMES_IDS_LEFT_CTX
from constants import DNAME_IN_DEF, DNAME_OUT_DEF, DNAME_STAT_DEF, DNAME_FIG_DEF, FNAME_DF_SUVR_BASE



def reconall_full(df_sessions, dname_data, force=False):
	dname_fs = os.path.join(dname_data, 'freesurfer')
	for i, row in df_sessions.iterrows():
		if row['do_reconall'] == 1 and not force:
			continue
		fname_pet, fname_anat = row['fname_pet'], row['fname_anat']
		subid_fs = f'{row["subid"]}_{row["sesid"]}'
		tprint(f'$MSegmenting {subid_fs}')
		do_reconall(dname_fs, subid_fs, fname_anat)
		# UPDATING DATAFRAME
		df_sessions.loc[i, 'do_reconall'] = 1
		df_sessions.loc[i, 'dname_fs'] = os.path.join(dname_fs, subid_fs)
		save_status_spreadsheet(df_sessions)



def segment_stem_full(df_sessions, dname_data, force=False):
	dname_fs = os.path.join(dname_data, 'freesurfer')
	for i, row in df_sessions.iterrows():
		if row['segment_stem'] == 1 and not force:
			continue
		subid_fs = f'{row["subid"]}_{row["sesid"]}'
		tprint(f'$MSegmenting stem for {subid_fs}')
		do_segment_brainstem(dname_fs, subid_fs)
		# UPDATING DATAFRAME
		df_sessions.loc[i, 'segment_stem'] = 1
		df_sessions.loc[i, 'dname_fs'] = os.path.join(dname_fs, subid_fs)
		save_status_spreadsheet(df_sessions)



def register_full(df_sessions, dname_data, force=False):
	os.makedirs(os.path.join(dname_data, 'registration'), exist_ok=True)
	for i, row in df_sessions.iterrows():
		if row['register_mri'] == 1 and not force:
			continue
		subid_fs = f'{row["subid"]}_{row["sesid"]}'
		tprint(f'$MRegistering {subid_fs}')
		# GETTING SEGMENTATION FILES
		files_to_segment = get_segment_filenames(row['dname_fs'])
		# PERFORMING REGISTRATION
		fname_pet, fname_anat = row['fname_pet'], row['fname_anat']
		dname_reg = os.path.join(dname_data, 'registration', subid_fs)
		do_registration_full(fname_pet, fname_anat, files_to_segment, dname_reg)
		# UPDATING DATAFRAME
		df_sessions.loc[i, 'register_mri'] = 1
		df_sessions.loc[i, 'dname_reg'] = dname_reg
		save_status_spreadsheet(df_sessions)



def plot_full(dfs_suvr, dname_fig):
	def savefig(*fname):
		nonlocal fig
		fname = os.path.join(dname_fig, *fname)
		fig.savefig(fname)
	os.makedirs(dname_fig, exist_ok=True)
	fig, ax = plot_bar(dfs_suvr, reference=None)
	savefig('bar_suv.png')
	for sesid in dfs_suvr.keys():
		fig, ax = plot_bihemi(dfs_suvr, sesid, reference=None)
		savefig(f'bar_suv_lr_key_{sesid}.png')
		fig, ax = plot_bihemi(dfs_suvr, sesid, reference=None, target_names_ids_left=TARGET_NAMES_IDS_LEFT_CTX)
		savefig(f'bar_suv_lr_ctx_{sesid}.png')



def should_run_module(args, module, name):
	val = getattr(args, module) or args.all
	if args.invert: val = not val
	prefix = '$42mPERFORMING' if val else '$41mSKIPPING'
	tprint(f'{prefix} {name.upper()}$0m\n', pre='\n')
	return val



def main(args):
	df_sessions = load_status_spreadsheet(args)
	if should_run_module(args, 'do_reconall', 'recon-all segmentation'):
		reconall_full(df_sessions, args.outdir, force=args.force)
	if should_run_module(args, 'segment_stem', 'brainstem segmentation'):
		segment_stem_full(df_sessions, args.outdir, force=args.force)
	if should_run_module(args, 'qc_segment_mri', 'segmentation quality control'):
		qc_segmentation(df_sessions)
	if should_run_module(args, 'register_mri', 'registration'):
		register_full(df_sessions, args.outdir, force=args.force)
	if should_run_module(args, 'qc_register_mri', 'registration quality control'):
		qc_registration(df_sessions)
	if should_run_module(args, 'calculate_suvr', 'SUVR calculation'):
		dfs_suvr = calculate_suvrs(df_sessions)
		save_suvr_spreadsheet(dfs_suvr, args.statdir)
		save_status_spreadsheet(df_sessions) # only save after SUVR spreadsheet is saved
	if should_run_module(args, 'plot_suvr', 'plotting'):
		dfs_suvr = pd.read_excel(os.path.join(args.statdir, FNAME_DF_SUVR_BASE), sheet_name=None)
		plot_full(dfs_suvr, args.figdir)



if __name__ == '__main__':
	# Initializing all command line arguments
	parser = argparse.ArgumentParser(description='Pipeline to be run on Khurana lab\'s TSPO data')
	parser.add_argument('-i', '--input', help='Path to input status file')
	parser.add_argument('-o', '--outdir', default=DNAME_OUT_DEF, help='Path to output directory')
	parser.add_argument('-s', '--statdir', default=DNAME_STAT_DEF, help='Path to status/SUVR file directory')
	parser.add_argument('-g', '--figdir', default=DNAME_FIG_DEF, help='Path to plot/figure directory')
	parser.add_argument('-a', '--all', action='store_true', help='Run all modules')
	parser.add_argument('-f', '--force', action='store_true', help='Run on all scans even if they\'ve been run before')
	parser.add_argument('-v', '--invert', action='store_true', help='Swap true/false values for module call arguments')
	parser.add_argument('--do_reconall', action='store_true', help='Perform FreeSurfer recon-all')
	parser.add_argument('--segment_stem', action='store_true', help='Perform FreeSurfer brainstem segmentation')
	parser.add_argument('--qc_segment_mri', action='store_true', help='Pause for quality control of segmentation')
	parser.add_argument('--register_mri', action='store_true', help='Registers MRI and segmentations to PET space')
	parser.add_argument('--qc_register_mri', action='store_true', help='Pause for quality control of registration')
	parser.add_argument('--calculate_suvr', action='store_true', help='Calculates SUVs and SUVRs')
	parser.add_argument('--plot_suvr', action='store_true', help='Plots SUVs and SUVRs')
	args = parser.parse_args()
	
	# Calling main pipeline function
	main(args)
