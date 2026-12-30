import os

import astropy.io.fits as fits
import numpy as np

from .utils import download_resources, to_little_endian


__all__ = ["load_micropupil_for_filter"]


def get_micropupil_filename(filter_name: str | None = None) -> str | dict[str, str]:
    """
    Loads the micropupil filename map.

    Parameters
    ----------
    filter_name : str | None
        The filter name to retrieve the micropupil filename for.
        If None, returns a dict of all filter names and their corresponding micropupil filenames.

    Returns
    -------
    str | dict[str, str]
        The micropupil filename for the filter, or a dictionary mapping all filter names to
        their micropupil filenames if filter_name is None.
    """
    filepath = os.path.join(download_resources(), "Micropupils", "micropupil_filemap.txt")
    data = np.genfromtxt(filepath, dtype=None, names=True, delimiter=",", encoding="utf-8")

    out = {}
    for filt, mp_file in zip(data["filter"], data["micropupil_file"]):
        out[filt] = mp_file

    if filter_name is not None:
        return out[filter_name]
    return out


def load_micropupil_for_filter(filter_name: str) -> np.ndarray:
    """
    Load the micropupil for a filter.

    Parameters
    ----------
    filter_name : str
        The filter name.

    Returns
    -------
    mp : np.ndarray
        The micropupil for the filter, oversampled by 15x and not convolved by the pixel response_function.
    """
    filepath = os.path.join(
        download_resources(),
        "Micropupils",
        get_micropupil_filename(filter_name),
    )
    mp = fits.getdata(filepath, ext=0)
    return to_little_endian(mp)
