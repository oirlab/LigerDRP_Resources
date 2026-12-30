import os
import numpy as np

from .utils import download_resources

__all__ = ['load_throughputs']

def load_throughputs(
    instrument_name : str,
    instrument_mode : str,
    ifs_mode : str | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """
    Load the appropriate throughput samples for this instrument.

    Returns
    -------
    waves_tput : np.ndarray
        The wavelengths in microns where the throughput is sampled.
    inst_tput : np.ndarray
        The instrument throughput at each wavelength.
    """
    instrument = instrument_name.lower()
    if instrument == 'liger':
        return _load_liger_throughputs(instrument_mode, ifs_mode)
    else:
        raise ValueError(f"Invalid instrument_name {instrument_name=}")

###########################
#### Liger Throughputs ####
###########################

def _get_liger_throughput_filename(
    instrument_mode : str,
    ifs_mode : str | None
) -> str:
    if instrument_mode.lower() == 'img':
        return 'liger_imager_tput.txt'
    elif instrument_mode.lower() == 'ifs':
        if ifs_mode is None:
            raise ValueError("ifs_mode is required when instrument_mode is 'ifs'")
        ifs_mode = ifs_mode.lower()
        if ifs_mode == 'slicer':
            return 'liger_slicer_tput.txt'
        elif ifs_mode == 'lenslet':
            return 'liger_lenslet_tput.txt'
        else:
            raise ValueError(f"Invalid ifs_mode {ifs_mode=}")
    else:
        raise ValueError(f"Invalid instrument_mode {instrument_mode=}")


def _load_liger_throughputs(
    instrument_mode : str,
    ifs_mode : str | None
) -> tuple[np.ndarray, np.ndarray]:
    """
    Load the Liger throughput curve for the specified modes.

    Parameters
    ----------
    instrument_mode : str
        The instrument mode ('img', 'ifs').
    ifs_mode : str | None
        The IFS mode ('slicer', 'lenslet') if instrument_mode is 'ifs'.

    Returns
    -------
    waves_tput : np.ndarray
        The wavelengths in microns where the throughput is sampled.
    inst_tput : np.ndarray
        The instrument throughput at each wavelength.
    """
    filename = _get_liger_throughput_filename(instrument_mode, ifs_mode)
    filepath = os.path.join(download_resources(), 'Throughput', filename)
    waves_tput, inst_tput = np.loadtxt(filepath, delimiter=',', unpack=True, skiprows=1)
    return waves_tput, inst_tput
