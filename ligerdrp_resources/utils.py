from concurrent.futures import ThreadPoolExecutor
import html
import logging
import os
import re
import shutil

from astropy.config import get_cache_dir_path
import numpy as np
import requests


__all__ = [
    "download_resources",
    "get_cache_dir",
    "to_little_endian",
]

logger = logging.getLogger(__name__)

# Google Drive ID of the folder that holds all resources.
_GDRIVE_ID = "15vSPi9QRine2F2zhZ7xeSXJF7fMXZdoe"

# Number of files downloaded at the same time
Nworkers = 16


def get_cache_dir() -> str:
    """
    Returns the directory that the resources from Google Drive are cached in.

    The directory is the ``LIGERDRP_CACHE`` environment variable when it is set, and
    ``<astropy cache>/ligerdrp_resources`` otherwise.

    Returns
    -------
    str
        The cache directory. It is not created here.
    """
    path = os.environ.get("LIGERDRP_CACHE")
    if path:
        return os.path.expanduser(path)
    return os.path.join(get_cache_dir_path(), "ligerdrp_resources")


def _list_gdrive_folder(folder_id: str) -> list[tuple[str, str, bool]]:
    """
    Lists the files and folders directly inside a public Google Drive folder.

    Parameters
    ----------
    folder_id : str
        The Drive ID of the folder.

    Returns
    -------
    list[tuple[str, str, bool]]
        The Drive ID and name of each entry, and whether it is a folder.
    """
    response = requests.get(
        "https://drive.google.com/embeddedfolderview",
        params={"id": folder_id},
        timeout=60,
    )
    response.raise_for_status()
    entries = re.findall(
        r'id="entry-([-\w]+)".*?href="([^"]+)".*?<div class="flip-entry-title">(.*?)</div>',
        response.text,
        flags=re.DOTALL,
    )
    return [
        (entry_id, html.unescape(name), "/folders/" in href) for entry_id, href, name in entries
    ]


def _download_gdrive_file(file_id: str, path: str) -> None:
    """
    Downloads one public Google Drive file, unless it is already there.

    Parameters
    ----------
    file_id : str
        The Drive ID of the file.
    path : str
        The path to save the file to.
    """
    if os.path.isfile(path):
        return
    response = requests.get(
        "https://drive.google.com/uc",
        params={"id": file_id, "export": "download"},
        timeout=60,
    )
    response.raise_for_status()
    # Google answers with a web page instead of the file when it refuses a download
    if "Content-Disposition" not in response.headers:
        raise RuntimeError(
            f"Google Drive did not return the file {os.path.basename(path)} (ID {file_id})",
        )
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "wb") as f:
        f.write(response.content)
    os.rename(path + ".tmp", path)


def download_resources(use_cached: bool = True) -> str:
    """
    Downloads all resources from Google Drive and returns the path of the folder that holds them.

    The resources are saved in ``resources/`` under `get_cache_dir`. A copy that is already there is
    returned without contacting Google Drive, so cached resources need no internet connection. If the
    download fails, an error is raised, and the next call downloads only the files that are missing.

    Parameters
    ----------
    use_cached : bool, optional
        If True, an existing copy is returned without downloading it again. If False, an existing copy
        is replaced once the download succeeds.

    Returns
    -------
    str
        The path to the folder with the resources.
    """
    path = os.path.join(get_cache_dir(), "resources")
    if use_cached and os.path.isdir(path):
        return path

    # Download under another name, so that an interrupted download is not mistaken for a cached copy
    partial_path = path + ".partial"
    if not use_cached and os.path.isdir(partial_path):
        shutil.rmtree(partial_path)
    logger.info("Downloading resources from Google Drive to %s", path)

    with ThreadPoolExecutor(Nworkers) as executor:
        # List the folders one level at a time
        file_ids, file_paths = [], []
        folder_ids, folder_paths = [_GDRIVE_ID], [partial_path]
        while folder_ids:
            listings = list(executor.map(_list_gdrive_folder, folder_ids))
            parent_paths = folder_paths
            folder_ids, folder_paths = [], []
            for parent_path, entries in zip(parent_paths, listings):
                for entry_id, name, is_folder in entries:
                    ids, paths = (folder_ids, folder_paths) if is_folder else (file_ids, file_paths)
                    ids.append(entry_id)
                    paths.append(os.path.join(parent_path, name))
        if not file_ids:
            raise RuntimeError(f"Found no files in the Google Drive folder {_GDRIVE_ID}")

        # list() waits for the downloads and raises the error of any that failed
        list(executor.map(_download_gdrive_file, file_ids, file_paths))

    if os.path.isdir(path):
        shutil.rmtree(path)
    os.rename(partial_path, path)
    return path


def to_little_endian(arr: np.ndarray) -> np.ndarray:
    """
    Convert an array to little-endian byte order.

    Parameters
    ----------
    arr : np.ndarray
        The input array.

    Returns
    -------
    output : np.ndarray
        The input array with little-endian byte order.
    """
    if not isinstance(arr, np.ndarray):
        arr = np.asarray(arr)

    byteorder = arr.dtype.byteorder

    if byteorder == "<" or (byteorder == "=" and np.little_endian):
        return arr

    new_dtype = arr.dtype.newbyteorder("<")
    return arr.byteswap().view(new_dtype)
