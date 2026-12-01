import os
import shutil
import tempfile
import nibabel as nib
import numpy as np
import nifti2gif.core as nifti2gif

import imageio
from scipy.ndimage import zoom



"""
def overlay_two_niftis_to_gif(nifti_path_1, nifti_path_2, output_gif_path, size=1, fps=18, frameskip=1):
    \"""
    Overlays two 3D NIfTI files (File 1 = Red, File 2 = Green) as uint8 RGB
    and saves directly to output_gif_path.
    \"""
    # 1. Load images and squeeze out any extra singleton dimensions (e.g., 4D -> 3D)
    data1 = np.squeeze(nib.load(nifti_path_1).get_fdata())
    data2 = np.squeeze(nib.load(nifti_path_2).get_fdata())

    if data1.shape != data2.shape:
        raise ValueError(f"Shape mismatch: {data1.shape} vs {data2.shape}. Resample them to match first.")

    # Replace any NaNs with 0 to prevent casting errors
    data1 = np.nan_to_num(data1, nan=0.0)
    data2 = np.nan_to_num(data2, nan=0.0)

    # 2. Normalize each volume to 0-255 and cast explicitly to uint8
    def to_uint8(vol):
        vmax = np.max(vol)
        if vmax == 0:
            return np.zeros(vol.shape, dtype=np.uint8)
        norm = (vol / vmax) * 255.0
        return np.clip(norm, 0, 255).astype(np.uint8)

    r_vol = to_uint8(data1)
    g_vol = to_uint8(data2)
    b_vol = np.zeros_like(r_vol, dtype=np.uint8)

    # 3. Resize if size != 1
    if size != 1:
        r_vol = zoom(r_vol, size, order=1).astype(np.uint8)
        g_vol = zoom(g_vol, size, order=1).astype(np.uint8)
        b_vol = zoom(b_vol, size, order=1).astype(np.uint8)

    # 4. Build axial slices (oriented properly for viewing)
    frames = []
    for z in range(0, r_vol.shape[2], frameskip):
        r_slice = np.rot90(r_vol[:, :, z])
        g_slice = np.rot90(g_vol[:, :, z])
        b_slice = np.rot90(b_vol[:, :, z])
        
        # Stack into an (H, W, 3) uint8 RGB frame
        rgb_frame = np.stack([r_slice, g_slice, b_slice], axis=-1).astype(np.uint8)
        frames.append(rgb_frame)

    # 5. Save directly to your target path
    os.makedirs(os.path.dirname(os.path.abspath(output_gif_path)), exist_ok=True)
    imageio.mimsave(output_gif_path, frames, fps=fps, loop=0)
    print(f"Overlay GIF successfully saved to: {output_gif_path}")
"""


def overlay_two_niftis_cropped_gif(
    nifti_path_1, 
    nifti_path_2, 
    output_gif_path, 
    size=1, 
    fps=18, 
    frameskip=1, 
    margin=4,
    noise_thresh=0.02
):
    """
    Crops out black background around the brain across both 3D NIfTI volumes,
    overlays them (File 1 = Red, File 2 = Green), and saves an Axial | Coronal | Sagittal GIF.
    
    Parameters:
        margin (int): Number of black pixels to keep around the brain edges.
        noise_thresh (float): Fraction of max intensity (0.0 to 1.0) below which voxels 
                              are treated as empty background noise when cropping.
    """
    # 1. Load images, reorient to standard RAS+, and squeeze 4D singletons
    img1 = nib.as_closest_canonical(nib.load(nifti_path_1))
    img2 = nib.as_closest_canonical(nib.load(nifti_path_2))
    
    data1 = np.nan_to_num(np.squeeze(img1.get_fdata()), nan=0.0)
    data2 = np.nan_to_num(np.squeeze(img2.get_fdata()), nan=0.0)

    if data1.shape != data2.shape:
        raise ValueError(f"Shape mismatch: {data1.shape} vs {data2.shape}. Resample them to match first.")

    # 2. Compute tight 3D bounding box combining both volumes
    # Threshold out faint background scanner noise so cropping is tight
    mask1 = data1 > (np.max(data1) * noise_thresh) if np.max(data1) > 0 else np.zeros_like(data1, dtype=bool)
    mask2 = data2 > (np.max(data2) * noise_thresh) if np.max(data2) > 0 else np.zeros_like(data2, dtype=bool)
    combined_mask = mask1 | mask2

    if np.any(combined_mask):
        coords = np.argwhere(combined_mask)
        min_coords = np.maximum(coords.min(axis=0) - margin, 0)
        max_coords = np.minimum(coords.max(axis=0) + margin + 1, data1.shape)

        # Crop both volumes to the exact 3D bounding box
        slices = tuple(slice(mn, mx) for mn, mx in zip(min_coords, max_coords))
        data1 = data1[slices]
        data2 = data2[slices]

    # 3. Normalize to 0-255 and cast to uint8
    def to_uint8(vol):
        vmax = np.max(vol)
        if vmax == 0:
            return np.zeros(vol.shape, dtype=np.uint8)
        return np.clip((vol / vmax) * 255.0, 0, 255).astype(np.uint8)

    r_vol = to_uint8(data1)
    g_vol = to_uint8(data2)
    b_vol = np.zeros_like(r_vol, dtype=np.uint8)

    # 4. Optional spatial scaling
    if size != 1:
        r_vol = zoom(r_vol, size, order=1).astype(np.uint8)
        g_vol = zoom(g_vol, size, order=1).astype(np.uint8)
        b_vol = zoom(b_vol, size, order=1).astype(np.uint8)

    rgb_vol = np.stack([r_vol, g_vol, b_vol], axis=-1)

    # Helper to vertically center-pad 2D RGB slices to uniform height
    def pad_to_height(slice_rgb, target_h):
        h, w, c = slice_rgb.shape
        if h == target_h:
            return slice_rgb
        pad_top = (target_h - h) // 2
        pad_bottom = target_h - h - pad_top
        return np.pad(slice_rgb, ((pad_top, pad_bottom), (0, 0), (0, 0)), mode='constant', constant_values=0)

    nx, ny, nz, _ = rgb_vol.shape
    max_h = max(ny, nz)
    max_dim = max(nx, ny, nz)
    frames = []

    # 5. Extract tightly cropped Axial, Coronal, and Sagittal slices
    for i in range(0, max_dim, frameskip):
        z_idx = min(int(round(i * (nz - 1) / max(1, max_dim - 1))), nz - 1)
        y_idx = min(int(round(i * (ny - 1) / max(1, max_dim - 1))), ny - 1)
        x_idx = min(int(round(i * (nx - 1) / max(1, max_dim - 1))), nx - 1)

        axial = pad_to_height(np.rot90(rgb_vol[:, :, z_idx, :]), max_h)
        coronal = pad_to_height(np.rot90(rgb_vol[:, y_idx, :, :]), max_h)
        sagittal = pad_to_height(np.rot90(rgb_vol[x_idx, :, :, :]), max_h)

        combined_frame = np.hstack([axial, coronal, sagittal]).astype(np.uint8)
        frames.append(combined_frame)

    # 6. Save directly to target path
    os.makedirs(os.path.dirname(os.path.abspath(output_gif_path)), exist_ok=True)
    imageio.mimsave(output_gif_path, frames, fps=fps, loop=0)
    print(f"Cropped 3-Plane Overlay GIF saved to: {output_gif_path}")



FNAMES_PET = [
	"/vast/pricelab/Vik_PBR06/data/PBR06_ATAXIA/sub-25/ses-01/pet/sub-25_ses-01_trc-pbr06_pet.nii.gz",
	"/vast/pricelab/Vik_PBR06/data/PBR06_ATAXIA/sub-25/ses-02/pet/sub-25_ses-02_trc-pbr06_pet.nii.gz",
	"/vast/pricelab/Vik_PBR06/PBR06_MASTER/rawdata/sub-25/ses-03/pet/sub-25_ses-03_trc-pbr06_pet.nii.gz",
]
FNAME_ANAT = "/vast/pricelab/Vik_PBR06/data/PBR06_ATAXIA/sub-25/ses-01/anat/sub-25_ses-01_desc-volumetric_T1w.nii.gz"
FNAME_APARC = "/vast/pricelab/projects/grace/pipeline/data/output/freesurfer/sub-25_ses-01/mri/aparc+aseg.nii"
FNAME_ASEG = "/vast/pricelab/projects/grace/pipeline/data/output/freesurfer/sub-25_ses-01/mri/aseg.nii"

DNAME_DATA = "/vast/pricelab/projects/grace/sub-25_analysis/data"
DNAME_GIF = "/vast/pricelab/projects/grace/sub-25_analysis/fig/gif"


for rtype in ('rigid', 'nonlinear'):
	for i, fname_pet in enumerate(FNAMES_PET):
		fname_gif = os.path.join(DNAME_GIF, f'overlay_{rtype}_pet2mr_ses-0{i+1}.gif')
		fname_mr2pet = os.path.join(DNAME_DATA, f'ses-0{i+1}', f'{rtype}_mr_2_pet.nii.gz')
		if os.path.isfile(fname_mr2pet):
			overlay_two_niftis_cropped_gif(fname_mr2pet, fname_pet, fname_gif, fps=15) #size=1)
