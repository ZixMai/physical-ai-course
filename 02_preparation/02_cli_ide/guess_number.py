"""Игра с воспроизводимыми проверками подсказок."""
from random import randint


def hint(secret: int, guess: int) -> str:
    if guess < secret:
        return "Загаданное число больше."
    if guess > secret:
        return "Загаданное число меньше."
    return "Угадали!"


def play() -> None:
    secret = randint(1, 100)
    while True:
        try:
            guess = int(input("Число от 1 до 100: "))
        except ValueError:
            print("Введите целое число.")
            continue
        print(hint(secret, guess))
        if guess == secret:
            return


if __name__ == "__main__":
    play()
