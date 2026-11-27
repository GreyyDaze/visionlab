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

    for name in ("open", "LZMAFile", "compress", "decompress"):
        setattr(stub, name, _unsupported)
    sys.modules["lzma"] = stub
