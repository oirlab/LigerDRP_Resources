import os
import re

from astropy.io import fits
import numpy as np

from .utils import download_resources, to_little_endian


__all__ = ["load_liger_psf", "load_keck_pupil_image"]

############################
#### Keck Analytic PSFs ####
############################


def load_keck_pupil_image() -> np.ndarray:
    """
    Load the Keck pupil FITS file and return the pupil image as a numpy array.

    Returns
    -------
    np.ndarray
        The Keck pupil image.
    """
    pupil_path = os.path.join(download_resources(), "PSFs", "kp_dig.fits")
    with fits.open(pupil_path) as hdulist:
        pupil_image = hdulist[0].data

    return to_little_endian(pupil_image)


####################
#### Liger PSFs ####
####################


def _get_liger_psf_filename(
    instrument_mode: str,
    wave: float,
    xs: float | None = None,
    ys: float | None = None,
    xdet: float | None = None,
    ydet: float | None = None,
) -> tuple[str, int]:

    # Determine "closest" PSFs in wavelength and position
    xs_ao = np.array([-15, -10, -5, 0, 5, 10, 15])
    ys_ao = np.array([-15, -10, -5, 0, 5, 10, 15])

    instrument_mode = instrument_mode.lower()
    if instrument_mode == "img":
        if xdet is not None and ydet is not None:
            # The center of the 2048 x 2048 detector is at (0, 0) arcsec. Pixels are counted
            # from 0, with whole numbers at their centers.
            scale = 0.01  # arcsec/pixel
            xs = scale * (xdet - 1023.5)
            ys = scale * (ydet - 1023.5)
        elif xs is None or ys is None:
            xs = 0
            ys = 0
    elif instrument_mode == "ifs":
        xs = 0
        ys = 0
    else:
        raise ValueError(f"Unknown instrument_mode '{instrument_mode}'.")

    xs = xs_ao[np.argmin(np.abs(xs_ao - xs))]
    ys = ys_ao[np.argmin(np.abs(ys_ao - ys))]

    if wave is None:
        raise ValueError("wave is required to select a PSF")
    liger_psf_bps = ["Y", "J", "H", "K"]
    liger_psf_filter_waves = np.array([1.02, 1.248, 1.65, 2.124])
    bp = liger_psf_bps[np.argmin(np.abs(liger_psf_filter_waves - wave))]
    if bp == "Y":
        filename = os.path.join(
            "PSFs_LTAO_11_09_19",
            "ltao_7x7_YJHK",
            "ltao_7_7_hy",
            f"evlpsfcl_1_x{xs}_y{ys}.fits",
        )
        hdunum = 1
    elif bp == "J":
        filename = os.path.join(
            "PSFs_LTAO_11_09_19",
            "ltao_7x7_YJHK",
            "ltao_7_7_kj",
            f"evlpsfcl_1_x{xs}_y{ys}.fits",
        )
        hdunum = 1
    elif bp == "H":
        filename = os.path.join(
            "PSFs_LTAO_11_09_19",
            "ltao_7x7_YJHK",
            "ltao_7_7_hy",
            f"evlpsfcl_1_x{xs}_y{ys}.fits",
        )
        hdunum = 0
    elif bp == "K":
        filename = os.path.join(
            "PSFs_LTAO_11_09_19",
            "ltao_7x7_YJHK",
            "ltao_7_7_kj",
            f"evlpsfcl_1_x{xs}_y{ys}.fits",
        )
        hdunum = 0

    return filename, hdunum


def load_liger_psf(
    instrument_mode: str,
    wave: float,
    xs: float | None = None,
    ys: float | None = None,
    xdet: float | None = None,
    ydet: float | None = None,
) -> tuple[np.ndarray, dict]:
    """
    Load a LIGER PSF for a given wavelength and position.

    Parameters
    ----------
    instrument_mode : str
        The instrument mode ('img', 'ifs') to determine which PSF to load.
    wave : float
        The wavelength in microns.
    xs : float | None
        The x position in arcseconds.
    ys : float | None
        The y position in arcseconds.
    xdet : float | None
        The x detector position in pixels.
    ydet : float | None
        The y detector position in pixels.

    Returns
    -------
    tuple[np.ndarray, dict]
        The PSF image and its metadata.
    """

    # Get psf filepath and HDU
    psf_dir = os.path.join(download_resources(), "PSFs")
    filename, hdunum = _get_liger_psf_filename(
        instrument_mode=instrument_mode,
        wave=wave,
        xs=xs,
        ys=ys,
        xdet=xdet,
        ydet=ydet,
    )
    filepath = os.path.join(psf_dir, filename)

    # Load PSF
    psf, info = _read_liger_psf_file(filepath, hdunum)

    return psf, info


def _parse_liger_psf_loc(filename: str) -> tuple[int, int]:
    match = re.search(r"_x([-+]?\d+)_y([-+]?\d+)", os.path.basename(filename))
    x, y = match.group(1), match.group(2)
    x, y = int(x), int(y)
    return x, y


def _read_liger_psf_file(
    filename: str,
    hdunum: int | None = None,
) -> tuple[np.ndarray, dict]:
    with fits.open(filename) as hdulist:
        psf = hdulist[hdunum].data
        info = _parse_liger_psf_header(hdulist[hdunum].header)
        info["filename"] = filename
        info["hdunum"] = hdunum
        info["position"] = _parse_liger_psf_loc(filename)
    # Ensure odd shape
    # NOTE: This needs futher explanation why the PSFs have an even shape
    # NOTE: We may need to interpolate instead, TBD
    if psf.shape[0] % 2 == 0:
        psf = psf[1:, :].copy()
    if psf.shape[1] % 2 == 0:
        psf = psf[:, 1:].copy()
    psf = to_little_endian(psf)
    return psf, info


def _parse_liger_psf_header(header: fits.Header):
    info = {}
    info["r0"] = header["R0"] * 1e6  # meters -> microns
    info["l0"] = header["L0"] * 1e6  # meters -> microns
    info["wavelength"] = header["WVL"] * 1e6  # meters -> microns
    info["opd_sampling"] = header["DX"] * 1e6  # meters -> microns
    info["fft_grid"] = int(header["NFFT"].real)
    info["psf_sampling"] = header["DP"]
    info["sum"] = header["SUM"]
    info["itime"] = header["DT"]
    info["theta"] = float(header["THETA"].real)
    return info
