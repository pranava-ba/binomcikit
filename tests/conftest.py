"""Test-suite configuration.

Preview features warn on first use; the suite exercises them constantly, so the warning is silenced here
(``tests/test_preview.py`` re-enables it for the tests that check it).
"""

import os

os.environ.setdefault("BINOMCIKIT_PREVIEW_WARNINGS", "0")
