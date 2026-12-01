from matplotlib import pyplot as plt
import numpy as np

from format_excel import filter_str_search



TARGET_NAMES_IDS = {
	'Medulla': [175],
	'Pons': [174],
	'Midbrain': [173],
	'Thalamus': [10, 49],
	'Caudate': [11, 50],
	'Putamen': [12, 51],
	'Hippocampus': [17, 53],
	'Pallidum': [13, 52],
	'Precentral': [1024, 2024],
	'Paracentral': [1017, 2017],
	'CBW': [7, 46],
	'CBG': [8, 47],
}



TARGET_NAMES_IDS_LEFT_CTX = {
	'Banks Sup Temp Sulcus': [1001],
	'Caud Ant Cingulate': [1002],
	'Caud Mid Frontal': [1003],
	'Cuneus': [1005],
	'Entorhinal': [1006],
	'Fusiform': [1007],
	'Inf Parietal': [1008],
	'Inf Temporal': [1009],
	'Isthmus Cingulate': [1010],
	'Lat Occipital': [1011],
	'Lat Orbitofrontal': [1012],
	'Lingual': [1013],
	'Med Orbitofrontal': [1014],
	'Mid Temporal': [1015],
	'Parahippocampal': [1016],
	'Paracentral': [1017],
	'Pars Opercularis': [1018],
	'Pars Orbitalis': [1019],
	'Pars Triangularis': [1020],
	'Pericalcarine': [1021],
	'Postcentral': [1022],
	'Post Cingulate': [1023],
	'Precentral': [1024],
	'Precuneus': [1025],
	'Rost Ant Cingulate': [1026],
	'Rost Mid Frontal': [1027],
	'Sup Frontal': [1028],
	'Sup Parietal': [1029],
	'Sup Temporal': [1030],
	'Supramarginal': [1031],
	'Frontal Pole': [1032],
	'Temporal Pole': [1033],
	'Transverse Temporal': [1034],
	'Insula': [1035]
}



def plot_bar(dfs_stat, reference=None, target_names_ids=TARGET_NAMES_IDS, title=None, width=1, xbuffer=1, ylim=None, sesids=None):
	if sesids is None: sesids = list(dfs_stat.keys()) # default to all sesids
	target_names = list(target_names_ids.keys()) # ordered
	stat_name = 'SUV' if reference is None else 'SUVR'
	stat_col = 'SUV' if reference is None else f'SUVR_{reference}'
	
	fig, ax = plt.subplots(figsize=(1+(14/9)*len(target_names), 7), dpi=300)
	
	width = width / (xbuffer+len(sesids))
	x = np.arange(len(target_names))
	for i, sesid in enumerate(sesids):
		df_stat = dfs_stat[sesid]
		vals = [] # SUVs/SUVRs for this session ID
		for target_name in target_names:
			target_ids = target_names_ids[target_name]
			_df_stat = df_stat[df_stat['ID'].isin(target_ids)]
			_vals = (_df_stat['n_voxel'] * _df_stat[stat_col]) / _df_stat['n_voxel'].sum()
			vals.append(np.mean(_vals)) # weighted average of all ROIs in target region
		rects = ax.bar(x+width*i, vals, width, alpha=1, label=sesid)
		ax.bar_label(rects, fmt='%.2f', padding=3, fontsize=7.5)
	
	ax.set_ylabel(stat_name)
	ax.legend(frameon=True, bbox_to_anchor=(0.8, 0.8), loc='lower left')
	ax.set_xticks(x + (len(sesids)-1)*width*0.5)
	ax.set_xticklabels(target_names)
	if ylim is not None:
		ax.set_ylim(ylim)
	if title is not None:
		ax.set_title(title, pad=20)
	if len(target_names) > 15:
		plt.xticks(rotation=45, ha='right')
	return fig, ax



def plot_bihemi(dfs_suvr, sesid, reference=None, target_names_ids_left=None):
	df = dfs_suvr[sesid].set_index('label')
	labels_lh = filter_str_search(df.index, 'Left|left|lh')
	labels_rh = [x.replace('Left', 'Right').replace('left', 'right').replace('lh', 'rh') for x in labels_lh]
	df_lh, df_rh = df.loc[labels_lh], df.loc[labels_rh]
	df_rh['ID'] = list(df_lh['ID']) # we only need to reference the left hemisphere ROI ID
	dfs_lr = {'Left Hemisphere': df_lh, 'Right Hemisphere': df_rh}
	if target_names_ids_left is None:
		target_names_ids_left = {k:[v[0]] for k,v in TARGET_NAMES_IDS.items() if len(v)==2}
	return plot_bar(dfs_lr, reference, target_names_ids_left)
