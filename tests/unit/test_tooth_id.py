import pytest

from dentrecon.core.tooth_id import Arch, ToothClass, ToothId


@pytest.mark.parametrize(
    ("fdi", "universal", "palmer"),
    [
        ("18", 1, "UR8"),
        ("11", 8, "UR1"),
        ("21", 9, "UL1"),
        ("28", 16, "UL8"),
        ("38", 17, "LL8"),
        ("31", 24, "LL1"),
        ("41", 25, "LR1"),
        ("48", 32, "LR8"),
        ("46", 30, "LR6"),
    ],
)
def test_fdi_universal_palmer(fdi: str, universal: int, palmer: str) -> None:
    tooth = ToothId.from_fdi(fdi)
    assert tooth.universal == universal
    assert tooth.palmer == palmer
    assert ToothId.from_universal(universal) == tooth


def test_round_trip_all_32() -> None:
    fdis = {ToothId.from_universal(n).fdi for n in range(1, 33)}
    assert len(fdis) == 32


def test_class_and_arch() -> None:
    t = ToothId.from_fdi(46)
    assert t.tooth_class is ToothClass.FIRST_MOLAR
    assert t.arch is Arch.MANDIBULAR
    assert t.canonical == "FDI-46"


@pytest.mark.parametrize("bad", ["51", "19", "1", "ab", "100"])
def test_rejects_invalid(bad: str) -> None:
    with pytest.raises(ValueError):
        ToothId.from_fdi(bad)
