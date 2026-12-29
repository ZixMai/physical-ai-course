from unittest.mock import patch, create_autospec
from functools import cmp_to_key
import pytest
import logic
from services import DatabaseConnector
from students import compare, calculate_student_stats, count_excellent_students, generate_report


@pytest.mark.parametrize("age,expected", [
    (0, "ребёнок"), (10, "ребёнок"), (17, "ребёнок"), (18, "взрослый"),
    (35, "взрослый"), (64, "взрослый"), (65, "пожилой"), (98, "пожилой"),
])
def test_groups(age, expected):
    with patch("logic.UserAPI", autospec=True) as api:
        api.return_value.get_user.return_value = {"age": age}
        assert logic.get_user_status(14) == expected
        api.return_value.get_user.assert_called_once_with(14)


@pytest.mark.parametrize("data,exc", [
    (None, ValueError), ({}, TypeError), ({"age": None}, TypeError),
    ({"age": -1}, TypeError), ({"age": True}, TypeError),
    ({"age": "25"}, TypeError), ({"age": 20.5}, TypeError),
])
def test_bad_age(data, exc):
    with patch("logic.UserAPI", autospec=True) as api:
        api.return_value.get_user.return_value = data
        with pytest.raises(exc):
            logic.get_user_status(12)


def test_db():
    db = create_autospec(DatabaseConnector, instance=True)
    db.fetch_user.side_effect = lambda uid: {"id": uid, "name": "Тестовый пользователь"}
    assert db.fetch_user(45) == {"id": 45, "name": "Тестовый пользователь"}
    db.fetch_user.assert_called_once_with(45)


@pytest.mark.parametrize("n", [7, 8, 9, 15, 16, 17])
def test_length(n):
    value = "Q1" + "x" * (n - 2)
    if 8 <= n <= 16:
        assert logic.is_strong_password(value)
    else:
        with pytest.raises(ValueError):
            logic.is_strong_password(value)


@pytest.mark.parametrize("value", ["a" * 10, "B" * 9, "5" * 11])
def test_missing_category(value):
    assert not logic.is_strong_password(value)


def test_order():
    row = dict(first_name="Ия", last_name="Е", grade=4)
    rows = [dict(row, last_name="Ж"), dict(row, last_name="Ё"), row,
            dict(row, grade=5), dict(row, first_name="Ада")]
    assert sorted(rows, key=cmp_to_key(compare)) == [rows[i] for i in [3, 4, 2, 1, 0]]
    assert compare(row, row.copy()) == 0


@pytest.mark.parametrize("update,exc", [({"grade": True}, TypeError), ({"grade": "5"}, TypeError),
                         ({"first_name": None}, ValueError), ({"last_name": " "}, ValueError),
                         ({"grade": float("nan")}, ValueError)])
def test_bad_record(update, exc):
    row = dict(first_name="Ия", last_name="Е", grade=4)
    with pytest.raises(exc):
        compare(row, row | update)
    with pytest.raises(ValueError):
        compare({}, row)


def test_stats():
    rows = [dict(name="А", grades=g, attendance=a) for g, a in
            [([4, 5], .9), ([], .9), ([5], .8), ([5], .81), ([2], 1)]]
    stats = calculate_student_stats(rows)
    assert count_excellent_students(rows) == 1
    assert [r["status"] for r in stats] == [
        "хорошист", "нет оценок", "хорошист", "отличник", "неуспевающий"]
    assert all(r["best_overall"] == 5 for r in stats)
    assert calculate_student_stats(rows[1:2])[0]["best_overall"] is None
    assert "нет данных" in generate_report(rows)
    assert generate_report(rows).endswith("не сдал")
    assert calculate_student_stats([]) == []


def test_examples():
    c = logic.TemperatureConverter
    assert c.to_celsius(32) == 0 and c.to_fahrenheit(100) == 212
    assert c.to_celsius(c.to_fahrenheit(-12.4)) == pytest.approx(-12.4)
    assert logic.fibonacci(6) == [0, 1, 1, 2, 3, 5]
