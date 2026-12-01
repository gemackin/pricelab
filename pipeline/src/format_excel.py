import pandas as pd
import os
import matplotlib
import re



if not hasattr(matplotlib, 'colormaps'):
    matplotlib.colormaps = matplotlib.cm



FNAME_FS_TITLE_LUT = '/vast/pricelab/projects/grace/pipeline/src/freesurfer_name_lut.csv'



# Filters out elements of a list that do not contain a substring
def filter_str_search(arr, ptn, escape=False):
	contains = lambda x: re.search(ptn, x) is not None
	if escape: contains = lambda x: ptn in x
	return list(filter(contains, arr))



def format_suvr_spreadsheet(fname_in, fname_out, same_directory=True):
	dfs = pd.read_excel(fname_in, sheet_name=None)
	df_fs_lut = pd.read_csv(FNAME_FS_TITLE_LUT).set_index('fs_label')
	
	# Selecting only labels that I have titles for (e.g. "Left..." instead of "ctx-lh-...")
	label_names = dfs[list(dfs.keys())[0]]['label'] # TODO: maybe take intersection of all sessions
	label_names = list(filter(lambda x: x in df_fs_lut.index, label_names))
	for name, df in dfs.items():
		dfs[name] = df[df['label'].isin(label_names)]
	
	# Initializing output DataFrame
	df_full = pd.DataFrame(index=dfs[list(dfs.keys())[0]]['ID'])  # TODO: maybe take intersection of all sessions
	get_name = lambda x: df_fs_lut.loc[x, 'name']
	df_full['Region'] = list(map(get_name, label_names))
	df_full['n_voxel'] = 0
	
	# Populating columns of the output DataFrame
	for subid_fs, df in dfs.items():
		df = df.set_index('ID')
		cols_stats_single = filter_str_search(df.columns, 'SUV')
		for col in cols_stats_single:
			df_full[f'{col}_{subid_fs}'] = df[col]
		df_full['n_voxel'] += df['n_voxel']
	
	# Preparing to average left and right
	df_full = df_full.reset_index(drop=True)
	df_full = df_full.set_index('Region')
	
	labels_lh = filter_str_search(df_full.index, 'Left') # formerly "Region" columns
	cols_suv = sorted(filter_str_search(df_full.columns, 'SUV_'))
	cols_suvr = sorted(filter_str_search(df_full.columns, 'SUVR_'))
	cols_stats = cols_suv + cols_suvr # all the columns to average left/right
	
	# Averaging left and right hemispheres
	for label_lh in labels_lh:
		label_rh = label_lh.replace('Left', 'Right')
		label_both = label_lh.replace('Left ', '')
		row_lh, row_rh = df_full.loc[label_lh], df_full.loc[label_rh]
		suvr_lh, suvr_rh = row_lh[cols_stats], row_rh[cols_stats]
		weight_lh, weight_rh = row_lh['n_voxel'], row_rh['n_voxel']
		df_full.loc[label_both] = (suvr_lh*weight_lh + suvr_rh*weight_rh) / (weight_lh+weight_rh)
	
	# Getting the right columns in the right order
	df_full = df_full.reset_index()
	df_full = df_full[['Region', *cols_stats]]
	
	# Color-coding the columns
	first_scan = list(dfs.keys())[0]
	cols_stats_single = filter_str_search(df_full.columns, first_scan, escape=True)
	cols_stats_prefixes = [col.replace(first_scan, '') for col in cols_stats_single]
	df_style = df_full.style # initial value
	for i, prefix in enumerate(cols_stats_prefixes):
		cmap = ('Blues', 'Oranges', 'Greens', 'Reds', 'Purples')[i % 5]
		df_style = color_code_columns(df_full, df_style, prefix, cmap=cmap)
	
	# Exporting the DataFrame
	if same_directory:
		fname_out = os.path.join(os.path.dirname(fname_in), fname_out)
	df_style.to_excel(fname_out, engine='openpyxl', index=False)



def color_code_columns(df, df_style, prefix, cmap='Greens'):
	cols = filter_str_search(df.columns, prefix)
	data = df[cols].to_numpy()
	vmin, vmax = data.min(), data.max()
	return df_style.background_gradient(cmap=cmap, subset=cols, vmin=vmin, vmax=vmax)
