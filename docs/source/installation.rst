Installation
============

**In most cases, this package is installed as a dependency of the main data reduction pipeline (ligerdrp) and simulator (ligersim), and users do not need to install this package separately.**

Below are instructions for manually installing this package.

Python Environment
------------------

It is highly recommended users create a new Python environment with either `venv <https://docs.python.org/3/library/venv.html>`_, `Anaconda <https://conda.io/projects/conda/en/latest/user-guide/tasks/manage-environments.html>`_, or `uv <https://docs.astral.sh/uv/pip/environments/>`_. The pipeline supports Python versions 3.14 or newer.

To create a **uv** environment specifically for the latest stable release of ``ligerdrp_resources`` (in this example, called **liger**)::

    uv venv liger --python 3.14

This will create a fresh Python 3.14 environment.

Once you have created your **uv** environment, activate it::

    source liger/bin/activate


Install from GitHub
-------------------

1. Clone the repository:

.. code-block:: bash

    git clone https://github.com/oirlab/LigerDRP_Resources.git

2. Install live version with pip:

.. code-block:: bash

   cd LigerDRP_Resources
   uv pip install -e .

The ``-e`` (editable) flag uses the specified package directory as the "live" source code, and does not copy it to the usual site-packages directory.

Configure Cache Directory
-----------------------------

The local cache directory can be specified with the environment variable

**LIGERDRP_CACHE**

The default location is ``ligerdrp_resources`` in the astropy cache directory, which is the result of:

.. code-block:: python

  from ligerdrp_resources import get_cache_dir
  get_cache_dir()

This will usually be ``~/.astropy/cache/ligerdrp_resources/``.
