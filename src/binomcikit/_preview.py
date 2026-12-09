"""Marks features that are *preview*: usable, tested, but outside the SemVer stability promise.

A preview function behaves normally, but the first call in a process emits a :class:`PreviewWarning`
and its docstring starts with a preview note.  Preview functions may change or move in any minor
release.  Silence the warning with ``warnings.simplefilter("ignore", binomcikit.PreviewWarning)`` or
by setting the environment variable ``BINOMCIKIT_PREVIEW_WARNINGS=0``.
"""

from __future__ import annotations

import functools
import os
import warnings

#: names of every preview function exported at the top level (filled in by :func:`preview`)
PREVIEW: set[str] = set()
_WARNED: set[str] = set()

_NOTE = (
    ".. admonition:: Preview\n"
    "   :class: warning\n\n"
    "   This is a preview feature: it is tested but is not covered by the stability promise\n"
    "   (see ``docs/versioning.md``) and may change in a minor release.\n\n"
)


class PreviewWarning(UserWarning):
    """Raised (once per function and process) when a preview feature is used."""


def preview(func):
    """Decorator: mark ``func`` as preview."""
    name = func.__name__
    PREVIEW.add(name)

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        if name not in _WARNED:
            _WARNED.add(name)
            if os.environ.get("BINOMCIKIT_PREVIEW_WARNINGS", "1") != "0":
                warnings.warn(
                    f"binomcikit.{name} is a preview feature and may change in a minor release "
                    "(set BINOMCIKIT_PREVIEW_WARNINGS=0 to silence this).",
                    PreviewWarning,
                    stacklevel=2,
                )
        return func(*args, **kwargs)

    wrapper.__doc__ = _NOTE + (func.__doc__ or "")
    setattr(wrapper, "__preview__", True)
    return wrapper


def is_preview(obj) -> bool:
    """``True`` if ``obj`` (a function or its name) is a preview feature."""
    name = obj if isinstance(obj, str) else getattr(obj, "__name__", "")
    return name in PREVIEW
