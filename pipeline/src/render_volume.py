import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider



VIEW_TITLES = ('Sagittal', 'Coronal', 'Axial')
KEY_LABELS = (*'12345678',) # keys to assign class labels



# Class representing a GUI to select coordinates within the brain
# > Move the sliders to change the view of the brain (a la FreeView)
# > Press number keys to assign a class label for the given mouse cursor location
# > Press "enter" key end selection and continue to watershed algorithm
class Viewer:
	def __init__(self, img, w=20, h=10, cmap='gray'):
		self.cmap = cmap
		self.img = img[::-1, ::-1, ::-1]
		self.pts = [] # seed points with labels
		self.ptr = [n//2 for n in self.img.shape] # initial slices shown
		self._init_render(w, h)
	
	
	# setting up Axes objects for slice views, message banner, and sliders
	def _init_render(self, w, h):
		self.fig, self.axes = plt.subplots(1, 3, figsize=(w, h))
		plt.subplots_adjust(top=0.9, bottom=0.2, wspace=0.01)
		self.views, self.sliders = [], []
		slider_axes = [] * 3
		for i, (ax, disp, title) in enumerate(zip(self.axes, self._get_displays(), VIEW_TITLES)):
			self.views.append(ax.imshow(disp, cmap=self.cmap))
			self._empty_ax(ax) # remove ticks and spines
			ax.set_title(title)
			ax_slider = self.fig.add_axes([0.15, 0.15-i*0.05, 0.7, 0.025])
			self.sliders.append(Slider(ax_slider, label=title, valmin=0,
				valmax=self.img.shape[i]-1, valinit=self.ptr[i], valstep=1))
		for i, slider in enumerate(self.sliders):
			slider.on_changed(self._update_slider(i)) # moving slider
		
		self._draw_pointer()
		
		self.ax_message = self.fig.add_axes([0.15, 0.95, 0.7, 0.025])
		self._empty_ax(self.ax_message)
		self.message = '' # message to be displayed at top of screen
		
		self.fig.canvas.mpl_connect('button_press_event', self._on_click) # changing slices
		self.fig.canvas.mpl_connect('key_press_event', self._on_key) # adding points
		plt.show(block=True) # pauses the code until the window is closed
	
	
	# changing slice view and pointer coordinates upon slider move
	def _update_slider(self, axis):
		def inner(val):
			self.ptr[axis] = int(val) # self.sliders[axis].val
			self._redraw()	
		return inner
	
	
	# removes ticks, axis labels, and spines from an Axes object
	def _empty_ax(self, ax):
		ax.set_xticks([])
		ax.set_yticks([])
		ax.set_xlabel('')
		ax.set_ylabel('')
		ax.set_title('')
		for spine in ax.spines.values():
			spine.set_visible(False)
	
	
	# returns sagittal, coronal, and axial slices of the brain (given the current pointer coordinates)
	def _get_displays(self):
		return [np.moveaxis(self.img, i, 0)[self.ptr[i]].T for i in range(3)]
	
	
	# updates slices and scatterplots for seed coordinates
	def _redraw(self):
		for view, display in zip(self.views, self._get_displays()):
			view.set_data(display)
		for ax in self.axes:
			for artist in list(ax.collections):
				artist.remove() # removing old scatterplot points
		for i, ax in enumerate(self.axes):
			for pt in self.pts:
				alpha = max(0.25, 1 - abs(pt[i+1]-self.ptr[i])/6) # proximity=6
				x, y = self._get_xy(pt[1:], i)
				ax.scatter(x, y, c=pt[0], cmap='Accent', marker='.', s=130,
					alpha=alpha, vmin=0, vmax=len(KEY_LABELS))
		self._draw_pointer()
		self.fig.canvas.draw_idle()
		
	
	# draws an "X" on each slice representing the location of other slices
	def _draw_pointer(self):
		for i, ax in enumerate(self.axes):
			x, y = self._get_xy(self.ptr, i)
			ax.scatter([x], [y], color=(1, 1, 0), marker='+', s=100)
	
	
	# return (x,y) coords for a specific slice of the image (e.g. sagittal)
	def _get_xy(self, coords, idx_ax):
		x, y, z = coords
		return ([y,z], [x,z], [x,y])[idx_ax]
		
	
	# update message in banner at top of window (displaying errors and whatnot)
	def _print(self, *message, sep=' '):
		self.message = sep.join(map(str, message))
		self.ax_message.clear() # removes message but also re-adds ticks
		self._empty_ax(self.ax_message) # removing ticks and whatnot again
		self.ax_message.text(0.5, 0.5, self.message, c='r', ha='center', va='center',
			transform=self.ax_message.transAxes) # ensuring message appears in the center
		self.fig.canvas.draw_idle() # update canvas
		print('Message:', self.message) # print to console too
		
	
	def _get_cursor_coords(self, e):
		if e.inaxes not in self.axes or None in (e.xdata, e.ydata):
			return None
		pt = [int(round(e.xdata)), int(round(e.ydata))] # [x,y]
		i = list(self.axes).index(e.inaxes) # axis index
		pt.insert(i, self.ptr[i]) # [x,y,k], [x,j,y], or [i,x,y]
		return pt
	
	
	# adding seed points upon button press or mouse click
	def _on_key(self, e):
		key = e.key # if hasattr(e, 'key') and e.key is not None else e.button
		if key == 'enter':
			plt.close(self.fig) # closes the window allowing the code to continue
			return
		elif key == 'h': # placeholder for "help" command I used in debugging
			self._print('Help command not configured')
			return
		elif key not in KEY_LABELS:
			self._print(f'Key not recognized: {key}')
			return # don't do anything
		pt = self._get_cursor_coords(e)
		if pt is None: return # not in Axes
		label = KEY_LABELS.index(key) + 1 # adding 1 because watershed uses 0 as unknown
		self.pts.append([label] + pt)
		self._print(f'Added point {pt} with label {label+1}')
		self._redraw()
	
	
	def _on_click(self, e):
		pt = self._get_cursor_coords(e)
		if pt is None: return # not in Axes
		if str(e.button) == 'MouseButton.LEFT':
			self.ptr = pt
			for i, slider in enumerate(self.sliders):
				slider.set_val(self.ptr[i])
		self._redraw()
	
	
	# returns marker array (containing seed coordinates) in the shape of the original image
	def get_markers(self):
		markers = np.zeros(self.img.shape)
		for pt in self.pts:
			x, y, z = pt[1:]
			markers[x, y, z] = pt[0]
		return markers.astype(int)
