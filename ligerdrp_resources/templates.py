import os

from .utils import download_resources


__all__ = ["get_templates_dir"]


def get_templates_dir() -> str:
    """
    Returns the directory of the templates, downloading the resources from Google Drive first if they are not cached.

    Returns
    -------
    str
        The path to the ``Templates`` folder.
    """
    return os.path.join(download_resources(), "Templates")
