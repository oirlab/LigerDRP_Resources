import numpy as np
import pytest

from ligerdrp_resources import load_keck_pupil_image, load_liger_psf


def test_liger_psfs():

    psf, info = load_liger_psf(instrument_mode="img", wave=1.65, xs=0, ys=0)

    for wave in (1.02, 1.248, 1.65, 2.124):
        psf, info = load_liger_psf(instrument_mode="IMG", wave=wave, xdet=1024, ydet=1024)
        assert np.isclose(info["wavelength"], wave)
        assert np.isclose(info["opd_sampling"], 15625)
        assert info["position"] == (0, 0)

    with pytest.raises(ValueError):
        load_liger_psf(instrument_mode="bad", wave=1.65)

    with pytest.raises(ValueError):
        load_liger_psf(instrument_mode="img", wave=None)


def test_keck_pupil():

    pupil_image = load_keck_pupil_image()

    assert isinstance(pupil_image, np.ndarray), "Loaded pupil image is not a numpy array"
