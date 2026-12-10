"""Setup script for pyavanza."""

from setuptools import find_packages, setup

NAME = "pyavanza"
LICENSE = "MIT License"
AUTHOR = "Claes Hallstrom"
URL = "https://github.com/claha/pyavanza"
EMAIL = "hallstrom.claes@gmail.com"

DESCRIPTION = "A python wrapper around the avanza api."

PACKAGES = find_packages()
PACKAGE_DATA = {"pyavanza": ["py.typed"]}

REQUIRES = [
    "aiohttp>=3.9.3",
]

CLASSIFIERS = [
    "Programming Language :: Python :: 3",
    "License :: OSI Approved :: MIT License",
]

setup(
    name=NAME,
    version="0.9.0",
    author=AUTHOR,
    author_email=EMAIL,
    description=DESCRIPTION,
    license=LICENSE,
    url=URL,
    packages=PACKAGES,
    package_data=PACKAGE_DATA,
    zip_safe=False,
    install_requires=REQUIRES,
    classifiers=CLASSIFIERS,
)
