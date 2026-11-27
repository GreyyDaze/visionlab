"""Install a local shim for Python builds without the _lzma C extension."""

from __future__ import annotations

import sys
import types

try:
    import lzma  # noqa: F401
except ModuleNotFoundError:
    stub = types.ModuleType("lzma")

    def _unsupported(*args, **kwargs):  # pragma: no cover - never called
        raise NotImplementedError("lzma not compiled into this interpreter")

    class _StubFile:
        def __init__(self, *args, **kwargs):
            pass

        def read(self, *args):
            return b""

        def write(self, *args):
            return 0

        def seek(self, *args):
            return 0

        def tell(self):
            return 0

    for name in ("open", "compress", "decompress",
                 "LZMACompressor", "LZMADecompressor"):
        setattr(stub, name, _unsupported)
    setattr(stub, "LZMAFile", _StubFile)
    for name in ("FORMAT_XZ", "FORMAT_ALONE", "FORMAT_RAW",
                 "CHECK_NONE", "CHECK_CRC32", "CHECK_CRC64", "CHECK_SHA256"):
        setattr(stub, name, 0)
    sys.modules["lzma"] = stub
