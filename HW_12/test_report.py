import pytest

from report import acceptable


@pytest.mark.parametrize(
    "value, expected", [(49.29, True), (100, True), (101, False), (float("nan"), False)]
)
def test_quality(value, expected):
    assert acceptable({"rmse": value}) is expected
