Quickstart
==========

Ensure you have followed the :doc:`installation instructions <../installation>` before proceeding with this quickstart guide.

Examples below assume the user has set the environment variable **LIGERDRP_CACHE** to a valid directory path, or is using the default cache directory.

The first call to any function below that needs the resources downloads all of them from Google Drive. To download them yourself, or to replace the cached copy with the latest one:

.. code-block:: python

    from ligerdrp_resources import download_resources

    resources_dir = download_resources()
    resources_dir = download_resources(use_cached=False)


Throughput
----------

Instrument throughput curves map wavelength (in microns) to fractional throughput for the imager and IFS modes.

Instrument throughputs are sampled at several wavelengths across the bandpass.

These values do **not** include the filter transmission.

.. code-block:: python

    from ligerdrp_resources.throughput import load_throughputs

    # Liger imager
    waves, tput = load_throughputs("liger", "img")

    # Liger IFS (slicer or lenslet)
    waves, tput = load_throughputs("liger", "ifs", "slicer")
    waves, tput = load_throughputs("liger", "ifs", "lenslet")

Both ``waves`` and ``tput`` are numpy arrays.


Filters
-------

A summary table of the filters:

.. code-block:: python

    from ligerdrp_resources.filters import load_filters_summary

    # Summary table — dict keyed by filter name
    filters = load_filters_summary()
    print(filters["K"])
    # -> {'filter': np.str_('K'), 'wavemin': np.float64(2.0), 'wavecenter': np.float64(2.2), 'wavemax': np.float64(2.4), 'bandwidth': np.float64(0.4), 'backmag': np.float64(15.1028), 'zpphot': np.float64(4564590399.386499), 'transmission_file': np.str_('iris_filter_K.txt')}


Filter transmission curves:

.. code-block:: python

    from ligerdrp_resources.filters import load_filter_transmission_curve

    # Transmission curve for a specific filter
    wave, trans = load_filter_transmission_curve("K")


Gratings
--------

A summary table of the IFS gratings:

.. code-block:: python

    from ligerdrp_resources.gratings import load_gratings_summary

    gratings = load_gratings_summary()
    print(gratings["K4000"])
    # -> {'grating': np.str_('K4000'), 'groov_density': np.int64(151), 'resolution': np.int64(4000), 'alpha': np.float64(10.3), 'dimension': np.float64(32.801), 'wavemin': np.float64(1.975), 'wavemax': np.float64(2.412), 'wavecenter': np.float64(2.1825)}


Templates
---------

The templates are in the ``Templates`` folder. The data simulator and pipeline use specific files stored there.

.. code-block:: python

    from ligerdrp_resources.templates import get_templates_dir

    # Path to the Templates folder
    templates_dir = get_templates_dir()


PSFs
----

Liger PSFs are selected by wavelength and position.

.. code-block:: python

    from ligerdrp_resources.psfs import load_liger_psf

    # Load the PSF closest to 1248 nm at position (0", 0")
    psf, info = load_liger_psf(
        instrument_mode='img', # Instrument mode: 'img' or 'ifs'
        wave=1.248, # Wavelength in microns
        xdet=1024, ydet=1024, # Detector coords
    )

Micropupils
-----------

Liger lenslet micropupils are selected by filter.

.. code-block:: python

    from ligerdrp_resources.micropupils import load_micropupil_for_filter

    # Load the micropupil for the KN2 filter
    mp = load_micropupil_for_filter(filter_name='KN2')
