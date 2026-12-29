"""One in-memory timer per user and chat. No network activity on import."""
import asyncio
import os
import re
from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message


class Timers:
    def __init__(self, sleep=asyncio.sleep):
        self.sleep = sleep
        self.active = {}

    def cancel(self, key):
        previous = self.active.pop(key, None)
        if previous is None:
            return False
        previous.cancel()
        return True

    def start(self, key, minutes, notify):
        if not 1 <= minutes <= 1440:
            raise ValueError("Допустимо от 1 до 1440 минут")
        self.cancel(key)

        async def run():
            try:
                await self.sleep(minutes * 60)
                if self.active.get(key) is asyncio.current_task():
                    await notify("Время вышло!")
            finally:
                if self.active.get(key) is asyncio.current_task():
                    del self.active[key]

        self.active[key] = asyncio.create_task(run())
        return self.active[key]


def parse(text):
    match = re.fullmatch(r"/timer(?:@\w+)?\s+([1-9][0-9]{0,3})m", text.strip())
    if not match or int(match[1]) > 1440:
        raise ValueError("Пример команды /timer 10m. Допустимо от 1 до 1440 минут.")
    return int(match[1])


def unit(n):
    if 11 <= n % 100 <= 14:
        return "минут"
    return {1: "минуту", 2: "минуты", 3: "минуты", 4: "минуты"}.get(n % 10, "минут")


dp = Dispatcher()
timers = Timers()


@dp.message(Command("timer"))
async def set_timer(message: Message):
    if message.from_user is None:
        return
    try:
        n = parse(message.text or "")
    except ValueError as exc:
        await message.answer(str(exc))
        return
    timers.start((message.chat.id, message.from_user.id), n, message.answer)
    await message.answer(f"Таймер на {n} {unit(n)} установлен")


@dp.message(Command("cancel"))
async def cancel_timer(message: Message):
    if message.from_user is None:
        return
    stopped = timers.cancel((message.chat.id, message.from_user.id))
    await message.answer("Таймер отменён" if stopped else "Нет активного таймера")


async def main():
    async with Bot(token=os.environ["BOT_TOKEN"]) as bot:
        await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
