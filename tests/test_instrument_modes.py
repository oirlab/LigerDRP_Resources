from ligerdrp_resources import make_instrument_modes_table


def test_instrument_modes():
    modes = make_instrument_modes_table()
    num_modes = 303
    assert len(modes) == num_modes, f"Expected {num_modes} modes for Liger, but got {len(modes)}."

    assert set(modes["PLATE_SCALE"][modes["IFS_MODE"] == "LENSLET"]) == {14, 31}
    assert set(modes["PLATE_SCALE"][modes["IFS_MODE"] == "SLICER"]) == {75, 150}
