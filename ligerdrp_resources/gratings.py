import os

import numpy as np

from .utils import download_resources


__all__ = ["load_gratings_summary"]


def load_gratings_summary() -> dict[str, dict]:
    """
    Loads the gratings summary file.

    Returns
    -------
    dict
        A dictionary containing information for each grating.
        Keys are grating names.
        Values are dictionaries with grating information.
    """
    filepath = os.path.join(download_resources(), "Gratings", "gratings_summary.txt")
    data = np.genfromtxt(filepath, dtype=None, names=True, delimiter=",", encoding="utf-8")
    out = {}
    for i, filt in enumerate(data["grating"]):
        out[filt] = {key: data[key][i] for key in data.dtype.names}
    return out
