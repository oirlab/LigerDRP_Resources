import tempfile

import pytest


@pytest.fixture(scope='session', autouse=True)
def use_temp_cache():
    """Points LIGERDRP_CACHE at a temporary directory that is deleted when the test session ends."""
    with tempfile.TemporaryDirectory() as cache_dir, pytest.MonkeyPatch.context() as mp:
        mp.setenv('LIGERDRP_CACHE', cache_dir)
        yield
