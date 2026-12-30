import os
import numpy as np

from .utils import download_resources

__all__ = [
    'load_filters_summary',
    'load_filter_transmission_curve'
]

def load_filters_summary(filter_name : str | None = None) -> dict:
    """
    Loads the filters summary file.

    Parameters
    ----------
    filter_name : str | None
        The filter name to load. If None, loads all filters.

    Returns
    -------
    dict
        If filter_name is None, a dictionary whose keys are filter names and whose values are
        dictionaries with filter information. Otherwise, the dictionary for that filter alone.
    """
    filepath = os.path.join(download_resources(), 'Filters', 'filters_summary.txt')
    data = np.genfromtxt(filepath, dtype=None, names=True, delimiter=',', encoding='utf-8')
    
    out = {}
    for i, filt in enumerate(data['filter']):
        out[filt] = {key : data[key][i] for key in data.dtype.names}

    if filter_name is not None:
        return out[filter_name]
    return out

def load_filter_transmission_curve(filter_name : str) -> tuple[np.ndarray, np.ndarray]:
    """
    Load the transmission curve for a filter.

    Parameters
    ----------
    filter_name : str
        The filter name.

    Returns
    -------
    wave : np.ndarray
        The wavelength grid (microns).
    trans : np.ndarray
        The transmission curve (0-1).
    """
    filepath = os.path.join(download_resources(), 'Filters', f'{filter_name}_transmission.txt')
    wave, trans = np.loadtxt(filepath, delimiter=',', unpack=True)
    return wave, trans
