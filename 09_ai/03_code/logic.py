from services import UserAPI


def get_user_status(user_id: int) -> str:
    data = UserAPI().get_user(user_id)
    if data is None:
        raise ValueError("Пользователь не найден")
    age = data.get("age")
    if type(age) is not int or age < 0:
        raise TypeError("В данных пользователя указан некорректный возраст")
    if age < 18:
        return "ребёнок"
    return "взрослый" if age < 65 else "пожилой"


def is_strong_password(password: str) -> bool:
    """Учебное условие для тестов граничных значений."""
    if not 8 <= len(password) <= 16:
        raise ValueError("Длина пароля должна быть от 8 до 16 символов")
    return any(c.isdigit() for c in password) and any(c.isupper() for c in password)


def fibonacci(n):
    """Возвращает первые n чисел ряда, начиная с нуля."""
    a, b = 0, 1
    result = []
    for _ in range(n):
        # Сохраняем текущее число до сдвига пары соседних значений.
        result.append(a)
        a, b = b, a + b
    return result


class TemperatureConverter:
    """Линейное преобразование температур без округления и ограничения диапазона."""

    @staticmethod
    def to_celsius(fahrenheit):
        """Переводит градусы Фаренгейта в градусы Цельсия.

        Args:
            fahrenheit (float): Показание в °F.

        Returns:
            float: Температура в °C. Например, 32 °F дают 0 °C.

        Raises:
            TypeError: Аргумент не поддерживает вычитание числа.
        """
        return (fahrenheit - 32) * 5 / 9

    @staticmethod
    def to_fahrenheit(celsius):
        """Переводит градусы Цельсия в градусы Фаренгейта.

        Args:
            celsius (float): Показание в °C.

        Returns:
            float: Температура в °F. Например, 100 °C дают 212 °F.

        Raises:
            TypeError: Аргумент не поддерживает нужные арифметические операции.
        """
        return celsius * 9 / 5 + 32
