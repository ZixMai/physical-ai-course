import pytest
from weather import weather_summary, keyword_report


def test_freezing():
    assert weather_summary({"city": "N", "current": {"temperature": 0}}) == "N · 0 °C"


def test_missing():
    with pytest.raises(ValueError):
        weather_summary({"city": "N"})


def test_words():
    assert keyword_report("Дождь, снег. Дождь!") == "дождь — 2\nснег — 1"
    assert keyword_report("...") == ""
