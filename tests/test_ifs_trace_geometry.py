import numpy as np
import pytest

from ligerdrp_resources.trace_geometry import load_ifs_array_mask, load_ifs_trace_geometry


def test_arr_mask():

    arr_mask = load_ifs_array_mask()

    assert isinstance(arr_mask, np.ndarray)
    assert arr_mask.shape == (128, 128)


def test_ifs_trace_geometry():

    x_pix, y_pix = load_ifs_trace_geometry(
        ifs_mode="lenslet",
        filter_name="KN2",
        resolution=4000,
    )

    assert isinstance(x_pix, np.ndarray)
    assert isinstance(y_pix, np.ndarray)
    assert x_pix.shape[0] == 128 * 128
    assert x_pix.shape[1] == 5
    assert y_pix.shape[0] == 128 * 128
    assert y_pix.shape[1] == 5


def test_ifs_trace_geometry_slicer():

    x_pix, y_pix = load_ifs_trace_geometry(
        ifs_mode="slicer",
        filter_name="Kbb",
        resolution=4000,
    )

    assert x_pix.shape == (88, 50)
    assert y_pix.shape == (88, 50)


def test_ifs_trace_geometry_missing_points():

    with pytest.raises(ValueError):
        load_ifs_trace_geometry(ifs_mode="lenslet", filter_name="Kbb", resolution=10000)
