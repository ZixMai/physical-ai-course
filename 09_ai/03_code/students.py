"""Валидация, сортировка и отчёт по синтетическим записям."""
import math
from unicodedata import normalize

ALPHABET = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"
ORDER = {ch: i for i, ch in enumerate(ALPHABET)}


def name_key(text):
    if not isinstance(text, str):
        raise TypeError("Имя и фамилия должны быть строками")
    if not text.strip():
        raise ValueError("Пустое имя или фамилия")
    return tuple(ORDER.get(c, 100 + ord(c)) for c in normalize("NFC", text.strip().casefold()))


def number(x):
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError("Ожидалось число")
    if isinstance(x, float) and not math.isfinite(x):
        raise ValueError("Нужно конечное число")
    return x


def require(record, keys):
    if not isinstance(record, dict):
        raise TypeError("Нужен словарь")
    for key in keys:
        if key not in record or record[key] is None:
            raise ValueError(f"Нет значения поля {key}")


def rank_key(row):
    require(row, ("grade", "last_name", "first_name"))
    return -number(row["grade"]), name_key(row["last_name"]), name_key(row["first_name"])


def compare(a, b):
    """Более высокая оценка раньше, затем фамилия и имя по русскому алфавиту."""
    left, right = rank_key(a), rank_key(b)
    return (left > right) - (left < right)


def get_student_status(average, attendance):
    if average is None:
        return "нет оценок"
    if average > 4.5 and attendance > .8:
        return "отличник"
    return "хорошист" if average >= 3 else "неуспевающий"


def is_passing_grade(grade):
    return grade is not None and number(grade) >= 3


def find_max_grade(grades):
    return max(grades, default=None)


def calculate_student_stats(students):
    rows = []
    best = None
    for student in students:
        require(student, ("name", "attendance", "grades"))
        name_key(student["name"])
        attendance = number(student["attendance"])
        if not 0 <= attendance <= 1:
            raise ValueError("Нужна доля посещений от 0 до 1")
        grades = student["grades"]
        if not isinstance(grades, (tuple, list)):
            raise TypeError("Нужен список оценок")
        if any(not 1 <= number(g) <= 5 for g in grades):
            raise ValueError("Оценка вне диапазона 1–5")
        average = sum(grades) / len(grades) if grades else None
        if grades:
            current = find_max_grade(grades)
            best = current if best is None else max(best, current)
        rows.append(dict(name=student["name"], average=average,
                         status=get_student_status(average, attendance),
                         last_grade=grades[-1] if grades else None))
    return [dict(row, best_overall=best) for row in rows]


def count_excellent_students(students):
    return sum(row["status"] == "отличник" for row in calculate_student_stats(students))


def generate_report(students_data):
    rows = calculate_student_stats(students_data)
    count = sum(r["status"] == "отличник" for r in rows)
    lines = [f"Отчёт по успеваемости (отличников {count})"]
    for row in rows:
        average = "—" if row["average"] is None else f"{row['average']:.1f}"
        result = "сдал" if is_passing_grade(row["last_grade"]) else "не сдал"
        if row["last_grade"] is None:
            result = "нет данных"
        lines.append(f"{row['name']} — {average} ({row['status']}) — {result}")
    return "\n".join(lines)
