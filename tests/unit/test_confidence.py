import pytest

from dentrecon.core.confidence import ConfidenceBand, ConfidenceThresholds, classify_confidence


@pytest.mark.parametrize(
    ("score", "band"),
    [
        (1.0, ConfidenceBand.HIGH),
        (0.95, ConfidenceBand.HIGH),
        (0.9499, ConfidenceBand.MODERATE),
        (0.85, ConfidenceBand.MODERATE),
        (0.8499, ConfidenceBand.LOW),
        (0.70, ConfidenceBand.LOW),
        (0.6999, ConfidenceBand.VERY_LOW),
        (0.0, ConfidenceBand.VERY_LOW),
    ],
)
def test_bands(score: float, band: ConfidenceBand) -> None:
    assert classify_confidence(score) is band


@pytest.mark.parametrize("score", [-0.01, 1.01])
def test_out_of_range(score: float) -> None:
    with pytest.raises(ValueError):
        classify_confidence(score)


def test_threshold_ordering_enforced() -> None:
    with pytest.raises(ValueError):
        ConfidenceThresholds(high=0.8, moderate=0.9, low=0.7)
