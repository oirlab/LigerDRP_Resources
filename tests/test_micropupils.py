import numpy as np

from ligerdrp_resources.micropupils import get_micropupil_filename, load_micropupil_for_filter


def test_get_micropupils():

    mp = load_micropupil_for_filter(filter_name="KN2")

    assert isinstance(mp, np.ndarray), "Micropupil is not a numpy array"
    assert mp.shape == (61, 61)
    assert mp.dtype.isnative
    assert get_micropupil_filename("KN2") == "mp2.0700.fits"
