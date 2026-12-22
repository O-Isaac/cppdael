import platform
import sys
from setuptools import setup, Extension, find_packages

with open("README.md", "r") as fh:
    long_description = fh.read()

extra_compile_args = []
if sys.platform != "win32":
    extra_compile_args.append("-std=c++2a")
if platform.machine() == "aarch64":
    extra_compile_args.append("-fsigned-char")

setup(
    name="cppdael_ng",
    description="Fast C++ Rijndael encryption and decryption for Python",
    author="tsunyoku",
    maintainer="O-Isaac",
    version="0.2.2",
    keywords=["python", "cpython", "rijndael", "aes", "encryption", "decryption"],
    classifiers=[
        "License :: OSI Approved :: GNU General Public License v3 (GPLv3)",
        "Operating System :: OS Independent",
        "Intended Audience :: Developers",
        "Programming Language :: Python",
        "Programming Language :: Python :: 3",
    ],
    url="https://github.com/O-Isaac/cppdael",
    download_url="https://github.com/O-Isaac/cppdael/tarball/main",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=find_packages(exclude=["*.github*"]),
    package_data={"cppdael": ["__init__.py*", "py.typed"]},
    ext_modules=[
        Extension(
            "cppdael.cppdael",
            ["extension.cpp", "rijndael.cpp"],
            language="c++",
            extra_compile_args=extra_compile_args,
        )
    ],
)
