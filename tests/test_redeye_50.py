import pytest

from arrow import arrow


def test_iana_timezone_known():
    assert arrow.Arrow.iana_timezone("BST") == "British Summer Time"


def test_iana_timezone_unknown():
    with pytest.raises(ValueError, match="not a recognized iana timezone"):
        arrow.Arrow.iana_timezone("NOPE")
