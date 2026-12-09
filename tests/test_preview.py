"""Preview features: marked, warned about once, silenceable, and listed."""

import os
import subprocess
import sys
import warnings

import pytest

import binomcikit as bk
from binomcikit import _preview


def test_version_is_consistent_everywhere():
    import pathlib
    import re

    root = pathlib.Path(__file__).resolve().parent.parent
    assert bk.__version__ == "6.0.0"
    assert re.search(r'^version = "6\.0\.0"', (root / "pyproject.toml").read_text(), re.M)
    assert 'version: "6.0.0"' in (root / "CITATION.cff").read_text()
    assert 'release = "6.0.0"' in (root / "docs" / "conf.py").read_text()


def test_preview_functions_are_marked_and_exported():
    assert bk.is_preview("paired_test") and bk.is_preview(bk.diff_interval)
    assert (
        bk.is_preview("dp_interval") and not bk.is_preview("ci") and not bk.is_preview(bk.interval)
    )
    assert {
        "paired_test",
        "pooled_estimate",
        "diff_interval",
        "seroprevalence_interval",
    } <= bk.PREVIEW
    assert bk.paired_test.__preview__
    assert "Preview" in bk.paired_test.__doc__ and "paired" in bk.paired_test.__name__
    assert {"PREVIEW", "PreviewWarning", "is_preview"} <= set(bk.__all__)


def test_warns_once_per_function_and_names_the_function(monkeypatch):
    monkeypatch.delenv("BINOMCIKIT_PREVIEW_WARNINGS", raising=False)
    _preview._WARNED.discard("paired_odds_interval")
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        bk.paired_odds_interval(5, 2)
        bk.paired_odds_interval(5, 2)
    hits = [x for x in w if issubclass(x.category, bk.PreviewWarning)]
    assert len(hits) == 1 and "paired_odds_interval" in str(hits[0].message)
    assert hits[0].filename.endswith("test_preview.py")  # attributed to the caller


def test_environment_variable_silences(monkeypatch):
    monkeypatch.setenv("BINOMCIKIT_PREVIEW_WARNINGS", "0")
    _preview._WARNED.discard("poisson_interval")
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        bk.poisson_interval(3)
    assert not [x for x in w if issubclass(x.category, bk.PreviewWarning)]


def test_stable_core_never_warns():
    with warnings.catch_warnings():
        warnings.simplefilter("error", bk.PreviewWarning)
        bk.ci(3, 20)
        bk.interval(3, 20, 0.05, "blaker")
        bk.sample_size(0.5, 0.1)
        bk.compare(3, 20)
        bk.pvalue(3, 20, 0.5)


def test_results_unchanged_by_the_wrapper():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        assert bk.paired_test(10, 5, 2, 20, "mcnemar").p_value == pytest.approx(0.2568, abs=1e-4)
        assert bk.diff_interval(56, 70, 48, 80)[0] < bk.diff_interval(56, 70, 48, 80)[1]


def test_subprocess_import_emits_nothing_until_a_preview_call():
    code = "import warnings; warnings.simplefilter('error'); import binomcikit"
    r = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, env={**os.environ}
    )
    assert r.returncode == 0, r.stderr
