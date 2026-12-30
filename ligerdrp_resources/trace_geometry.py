import os
import numpy as np

from .utils import download_resources

__all__ = [
    'load_ifs_array_mask',
    'load_ifs_trace_geometry',
]

def load_ifs_array_mask() -> np.ndarray:
    """
    Retrieve the IFS array mask.

    Returns
    -------
    arr_mask : np.ndarray
        The lenslet array mask.
    """
    filepath = os.path.join(download_resources(), 'TraceGeometry', 'arr_mask.npy')
    arr_mask = np.load(filepath)
    arr_mask = arr_mask.astype(np.int64)
    return arr_mask


def load_ifs_trace_geometry(
    ifs_mode : str,
    filter_name : str,
    resolution : int,
) -> tuple[np.ndarray, np.ndarray]:
    """
    Load the lenslet trace geometry for a given filter and resolution.

    Parameters
    ----------
    ifs_mode : str
        The IFS mode (lenslet or slicer).
    filter_name : str
        The name of the filter.
    resolution : int
        The spectral resolution.
    
    Returns
    -------
    x_pix : np.ndarray
        The trace positions along the dispersion axis (detector columns) in pixels.
    y_pix : np.ndarray
        The trace positions along the spatial axis (detector rows) in pixels.
    """
    trace_dir = os.path.join(download_resources(), 'TraceGeometry', ifs_mode.lower())
    name = f'{filter_name}_{int(resolution)}'

    # Slicer files are already in pixels. The low files hold the lower left point of each slice.
    if ifs_mode.lower() == 'slicer':
        x_pix = np.loadtxt(os.path.join(trace_dir, name, 'arr_slit_low_y.dat')).astype(np.float32)
        y_pix = np.loadtxt(os.path.join(trace_dir, name, 'arr_slit_low_x.dat')).astype(np.float32)
        return x_pix, y_pix

    # Load the lenslet trace geometry data
    filepath = os.path.join(trace_dir, f'{name}.csv')
    data = np.loadtxt(filepath, delimiter=" ")
    file_x_mm = data[:, [4, 6, 8, 10, 12]]
    file_y_mm = data[:, [5, 7, 9, 11, 13]]

    # Points that were never traced are stored as (0, 0)
    if np.any((file_x_mm == 0) & (file_y_mm == 0)):
        raise ValueError(f"Trace geometry file has missing trace points: {filepath}")

    # file y is the dispersion axis
    x_mm, y_mm = file_y_mm, file_x_mm

    # Convert to pixel coordinates. The IFS detector is 4096x4096 pixels.
    pixel_size_um = 15.0
    x_pix = x_mm * 1000.0 / pixel_size_um + 4096 / 2.0 - 0.5
    y_pix = y_mm * 1000.0 / pixel_size_um + 4096 / 2.0 - 0.5

    # Convert to float32
    x_pix = x_pix.astype(np.float32)
    y_pix = y_pix.astype(np.float32)

    return x_pix, y_pix
