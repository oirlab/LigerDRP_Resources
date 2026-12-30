import numpy as np
from ligerdrp_resources.filters import load_filters_summary, load_filter_transmission_curve

def test_filters_summary():
    
    fd = load_filters_summary()

    assert isinstance(fd, dict)
    assert len(fd) > 0

    for name, info in fd.items():
        assert info['wavemin'] > 0
        assert info['wavemax'] > info['wavemin'], f"wavemax <= wavemin for {name}"
        assert info['wavecenter'] > info['wavemin'], f"wavecenter <= wavemin for {name}"
        assert info['wavecenter'] < info['wavemax'], f"wavecenter >= wavemax for {name}"


def test_filters_curves():

    wave, trans = load_filter_transmission_curve(filter_name='Y')

    assert isinstance(wave, np.ndarray)
    assert isinstance(trans, np.ndarray)
    assert len(wave) > 0
    assert len(trans) > 0
