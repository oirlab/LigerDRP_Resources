import os

from ligerdrp_resources.templates import get_templates_dir


def test_templates():
    assert any(os.listdir(get_templates_dir())), "Templates directory is empty"
