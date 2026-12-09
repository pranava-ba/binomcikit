"""Small shared input checks, so every function treats numpy scalars and whole-number floats alike."""

from __future__ import annotations

import numbers


def is_real(value) -> bool:
    """``isinstance(value, numbers.Real)`` as a plain predicate (it does not narrow static types)."""
    return type(value) is float or type(value) is int or isinstance(value, numbers.Real)


def is_integral(value) -> bool:
    """``isinstance(value, numbers.Integral)`` as a plain predicate."""
    return type(value) is int or isinstance(value, numbers.Integral)


def is_whole(value) -> bool:
    """``True`` for an integer, a numpy integer, or a float with no fractional part (``2.0``)."""
    if isinstance(value, bool):
        return True
    if isinstance(value, numbers.Integral):
        return True
    return isinstance(value, numbers.Real) and float(value).is_integer()


_COUNT_NAMES = frozenset(
    {
        "n",
        "x",
        "h",
        "B",
        "s",
        "x1",
        "n1",
        "x2",
        "n2",
        "x0",
        "n0",
        "n11",
        "n12",
        "n21",
        "n22",
        "m",
        "N",
        "M",
    }
)


def _to_int(value):
    """Whole-number numpy/float scalars become Python ints (no dtype overflow, one result dtype); others pass through."""
    if isinstance(value, bool) or isinstance(value, int):
        return value
    if isinstance(value, numbers.Real) and float(value).is_integer():
        return int(value)  # type: ignore[call-overload]
    return value


def coerce_counts(func):
    """Wrap ``func`` so that count-like arguments (``n``, ``x``, ``h``, ...) given as numpy scalars or
    whole-number floats reach it as plain ``int``.  Arrays, lists and non-whole numbers are untouched, so
    the function's own validation still rejects them."""
    import functools
    import inspect

    try:
        params = list(inspect.signature(func).parameters)
    except (TypeError, ValueError):
        return func
    positions = [i for i, p in enumerate(params) if p in _COUNT_NAMES]
    if not positions:
        return func

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        # plain ints (the common case) skip the rebuild: it dominates the cost of ``interval()``
        for i in positions:
            if i < len(args) and type(args[i]) is not int:
                args = tuple(_to_int(a) if j in positions else a for j, a in enumerate(args))
                break
        for k in kwargs:
            if k in _COUNT_NAMES:
                kwargs[k] = _to_int(kwargs[k])
        return func(*args, **kwargs)

    setattr(wrapper, "__coerces_counts__", True)
    return wrapper
