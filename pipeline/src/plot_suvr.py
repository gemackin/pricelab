from gmackin import *





SESSION_DATES = {
	'ses-01': '10/15/24',
	'ses-02': '10/14/25',
	'ses-03': '5/26/26'
}
SESSIONS = list(SESSION_DATES.keys())



TARGET_NAMES_IDS = {
	'Medulla': [175], # from brain stem segmentation
	'Pons': [174], # from brain stem segmentation
	'Midbrain': [173], # from brain stem segmentation
	
	'Thalamus': [10, 49],
	
	'Caudate': [11, 50],
	'Putamen': [12, 51],
	
	'Hippocampus': [17, 53],
	'Pallidum': [13, 52],
	
	'Precentral': [1024, 2024],
	'Paracentral': [1017, 2017],
	
	'CBW': [7, 46],
	'CBG': [8, 47],
	
	# 'NAcc': [26, 58],
	# 'VDC': [28, 60],
	# 'Lingual': [1013, 2013],
	# 'PTR': [1020, 2020]
}


UNIHEMI_TARGET_NAMES_IDS = {
	'L Inferior Temporal': [1009], # 0.03
	'L Entorhinal': [1006], # 0.02
	# 'L Fusiform': [1007],
	# 'L Medial Orbitofrontal': [1014], # 0.02
	# 'L Rostral Anterior Cingulate': [1026], # 0.02
	'L Pars Triangularis': [1020],
	'R Lingual': [2013],
	'R Pericalcarine': [2021], # 0.07
	'R Isthmus Cingulate': [2010], # 0.05
	'R Precuneus': [2025], # 0.05
	'R Accumbens Area': [58], # 0.03
	# 'R Frontal Pole': [2032], # 0.02
	'R Superior Temporal': [2030], # -0.01
	'R Entorhinal': [2006], # -0.02
	'R Postcentral': [2022], # -0.02
	'R Supramarginal': [2031], # -0.02
}

UNIHEMI_TARGET_NAMES_IDS_KEY = {
	'L Thalamus': [10],
	'L Caudate': [11],
	'L Putamen': [12],
	'L Hippocampus': [17],
	'L Pallidum': [13],
	'L Precentral': [1024],
	'L Paracentral': [1017],
	'L CBW': [7],
	'L CBG': [8],
	
	'R Thalamus': [49],
	'R Caudate': [50],
	'R Putamen': [51],
	'R Hippocampus': [53],
	'R Pallidum': [52],
	'R Precentral': [2024],
	'R Paracentral': [2017],
	'R CBW': [46],
	'R CBG': [47],
}

SESSION_FMT_DF = pd.DataFrame.from_dict({
	'ses-01': ['solid', '#2472a3'],
	'ses-02': ['solid', '#c1382b'],
	'ses-03': ['solid', '#41bd28'],
}, orient='index', columns=['Linestyle', 'Color'])

DNAME_FIG = '/vast/pricelab/projects/grace/sub-25_analysis/fig/plot_suv'
FNAME_SUVR = 'sub-25_SUVs.xlsx'





def get_suvrs(fname_suvr, ref_name, target_names_ids=TARGET_NAMES_IDS):
	target_names = list(target_names_ids.keys())
	dfs = pd.read_excel(fname_suvr, sheet_name=None)
	suvrs = np.zeros((len(SESSIONS), len(target_names)))
	for i, session in enumerate(SESSIONS):
		df = dfs[session].set_index('id')
		for j, (label, fs_ids) in enumerate(target_names_ids.items()):
			suvr_col = 'SUV' # f'SUVR_{ref_name}'
			suvrs[i,j] = df.loc[fs_ids, suvr_col].mean()
	return pd.DataFrame(suvrs, index=SESSIONS, columns=target_names)





def plot_radar(df_suvr, title=None, fill=True, ylim=None, target_names_ids=TARGET_NAMES_IDS):
	def full_round(n, p = 3):
		if round(n, p) != n:
			return full_round(n, p - 1)
		return round(n, p)
	
	target_names = list(target_names_ids.keys())
    
	offset = 1/2 + 1 / len(target_names)
	angles = np.linspace(0, 2, len(target_names), endpoint = False)
	angles = (((angles- offset) % 2) * np.pi).tolist()

	fig, ax = plt.subplots(subplot_kw={'polar': True}, dpi=300, figsize=(8,8))
	ax.set_thetagrids(np.degrees(angles), target_names)
	ax.set_theta_direction(-1)
	ax.set_rlabel_position(-90)

	for sesid, row in df_suvr.iterrows():
		vals = list(row)
		ls, c = SESSION_FMT_DF.loc[sesid][['Linestyle', 'Color']]
		plot_kws = dict(label=f'{sesid} ({SESSION_DATES[sesid]})', c=c, ls=ls)
		ax.plot([], [], **plot_kws)
		ax.plot(angles + angles[:1], vals + vals[:1], c = c)
		if fill: ax.fill(angles, vals, c = c, alpha = 0.2)
    
	ax.set_xticklabels(ax.get_xticklabels(), fontsize = 'medium')
	ax.tick_params(size = 5) # Spacing x-labels from spines
	if ylim is not None:
		ax.set_ylim(ylim)
	yticks = list(map(lambda x: round(x, 1), ax.get_yticks())) # lmap(full_round, ax.get_yticks())[:-1] + ['']
	ax.yaxis.set_major_locator(mpl.ticker.FixedLocator(yticks))
	ax.set_yticklabels(yticks, ha = 'center', fontsize = 'small')
	ax.legend(frameon = True, bbox_to_anchor = (0.8, 0.9), loc = 'lower left')
	if title is not None:
		ax.set_title(title, pad = 20)
	fig.tight_layout()
	return fig, ax





def plot_bar(df_suvr, title=None, width=1, ylim=None, target_names_ids=TARGET_NAMES_IDS):
	target_names = list(target_names_ids.keys())
	
	fig, ax = plt.subplots(figsize=(1+(14/9)*len(target_names), 7))
	x = np.arange(len(df_suvr.columns))
	for i, (sesid, row) in enumerate(df_suvr.iterrows()):
		vals = list(row)
		offset = width * i
		c = SESSION_FMT_DF.loc[sesid, 'Color']
		label = f'{sesid} ({SESSION_DATES[sesid]})'
		rects = ax.bar(x + offset, vals, width, color=c, alpha=1, label=label)
		ax.bar_label(rects, fmt='%.2f', padding=3, fontsize=7.5)
	ax.legend(frameon = True, bbox_to_anchor = (0.8, 0.8), loc = 'lower left')
	"""for rect in rects:
		height = rect.get_height()
		ax.annotate(
			f'{height:.2f}',
			xy=(rect.get_x() + rect.get_width() / 2, height),
			xytext=(0, 3),  # 3 points vertical offset above the bar
			textcoords='offset points',
			ha='center',
			va='bottom',
		)"""
	ax.set_ylabel('SUVR')
	ax.set_xticks(x + width)
	ax.set_xticklabels(target_names)
	if ylim is not None:
		ax.set_ylim(ylim)
	if title is not None:
		ax.set_title(title, pad = 20)
	return fig, ax





if __name__ == '__main__':
	ylim = [0, 1] # [0.65, 1.35]
	for ref_name in ('noref',): #('whole_brain', 'cortex'):
		# ref_title = ref_name.replace('_', ' ').title()
		df_suvr = get_suvrs(FNAME_SUVR, ref_name)
		fig, ax = plot_radar(df_suvr, ylim=ylim)
		savefig(fig, os.path.join(DNAME_FIG, f'radar_{ref_name}.png'))
		title = 'Average SUVs' # f'Average SUVRs for {ref_title} Reference'
		fig, ax = plot_bar(df_suvr, width=0.28, ylim=ylim, title=title)
		savefig(fig, os.path.join(DNAME_FIG, f'bar_{ref_name}.png'))
		
		df_suvr_unihemi = get_suvrs(FNAME_SUVR, ref_name, target_names_ids=UNIHEMI_TARGET_NAMES_IDS)
		title = 'Unihemispheric SUVs' # f'Unihemispheric SUVRs for {ref_title} Reference'
		fig, ax = plot_bar(df_suvr_unihemi, width=0.28, ylim=ylim, target_names_ids=UNIHEMI_TARGET_NAMES_IDS, title=title)
		plt.xticks(rotation=45, ha="right") # ax.tick_params(axis="x", labelrotation=45, ha='right')
		savefig(fig, os.path.join(DNAME_FIG, f'bar_{ref_name}_unihemi.png'))
		
		df_suvr_unihemi_key = get_suvrs(FNAME_SUVR, ref_name, target_names_ids=UNIHEMI_TARGET_NAMES_IDS_KEY)
		title = 'Unihemispheric SUVs' # f'Unihemispheric SUVRs for {ref_title} Reference'
		fig, ax = plot_bar(df_suvr_unihemi_key, width=0.28, ylim=ylim, target_names_ids=UNIHEMI_TARGET_NAMES_IDS_KEY, title=title)
		plt.xticks(rotation=45, ha="right") # ax.tick_params(axis="x", labelrotation=45, ha='right')
		savefig(fig, os.path.join(DNAME_FIG, f'bar_{ref_name}_unihemi_key.png'))
