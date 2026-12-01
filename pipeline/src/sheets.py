import os
import pandas as pd

from gmackin import tprint

from constants import FNAME_DF_SESSIONS_BASE, FNAME_DF_SUVR_BASE, FNAME_DF_SUVR_FINAL_BASE, COLUMNS_DF_SESSIONS, DNAME_STAT_DEF
from format_excel import format_suvr_spreadsheet



def load_status_spreadsheet(args):
	global FNAME_DF_SESSIONS, DF_SESSIONS_FULL
	if args.input is not None and args.input.endswith('.xlsx'):
		FNAME_DF_SESSIONS = args.input
	else:
		FNAME_DF_SESSIONS = os.path.join(DNAME_STAT_DEF, FNAME_DF_SESSIONS_BASE)
	if os.path.isfile(FNAME_DF_SESSIONS):
		tprint('Loading status file')
		DF_SESSIONS_FULL = pd.read_excel(FNAME_DF_SESSIONS, sheet_name='modules')
		return DF_SESSIONS_FULL[DF_SESSIONS_FULL['ignore'] != 1]
	DF_SESSIONS_FULL = pd.DataFrame(columns=COLUMNS_DF_SESSIONS)
	save_status_spreadsheet(DF_SESSIONS_FULL)
	raise FileNotFoundError(FNAME_DF_SESSIONS)



def save_status_spreadsheet(df_sessions, dname_out=None, never_loaded=False):
	# Exports the excel file of scans and the modules that have been run on them
	global DF_SESSIONS_FULL, FNAME_DF_SESSIONS
	if never_loaded:
		DF_SESSIONS_FULL = df_sessions
		FNAME_DF_SESSIONS = os.path.join(dname_out, FNAME_DF_SESSIONS_BASE)
	DF_SESSIONS_FULL.loc[df_sessions.index] = df_sessions
	if not os.path.isfile(FNAME_DF_SESSIONS):
		DF_SESSIONS_FULL.to_excel(FNAME_DF_SESSIONS, sheet_name='modules', index=False)
		return
	with pd.ExcelWriter(FNAME_DF_SESSIONS, mode='a', engine='openpyxl', if_sheet_exists='replace') as writer:
		DF_SESSIONS_FULL.to_excel(writer, sheet_name='modules', index=False)



def save_suvr_spreadsheet(dfs_suvr, dname_out):
	fname_out = os.path.join(dname_out, FNAME_DF_SUVR_BASE)
	with pd.ExcelWriter(fname_out, engine='openpyxl') as writer:
		for sheet_name, df_suvr in dfs_suvr.items():
			df_suvr.to_excel(writer, sheet_name=sheet_name, index=False)
	format_suvr_spreadsheet(fname_out, FNAME_DF_SUVR_FINAL_BASE)
