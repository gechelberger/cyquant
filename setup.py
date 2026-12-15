import sys

from setuptools import Extension, setup

from Cython.Build import cythonize

MODULES = ("dimensions", "quantities", "util", "qmath")

# leave debug info out of the binaries; it triples their size
COMPILE_ARGS = [] if sys.platform == "win32" else ["-g0"]

extensions = [
    Extension(
        "cyquant." + name,
        sources=["cyquant/" + name + ".pyx"],
        language="c++",
        extra_compile_args=COMPILE_ARGS,
    )
    for name in MODULES
]

setup(
    ext_modules=cythonize(
        extensions,
        include_path=["."],
        compiler_directives={"language_level": "3", "embedsignature": True},
    ),
)
