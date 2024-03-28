from __future__ import annotations

import bundlens


def test_version_is_exposed() -> None:
    assert isinstance(bundlens.__version__, str)
    assert bundlens.__version__.count(".") >= 2
