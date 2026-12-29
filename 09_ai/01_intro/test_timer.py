import asyncio
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch
from timer_bot import Timers, parse, set_timer, cancel_timer


class TestTimers(unittest.IsolatedAsyncioTestCase):
    def test_format(self):
        self.assertEqual(parse("/timer 10m"), 10)
        for text in ["/timer 0m", "/timer 1441m", "/timer 1s", "/timer"]:
            with self.assertRaises(ValueError):
                parse(text)

    async def test_timeout(self):
        sleep, send = AsyncMock(), AsyncMock()
        timers = Timers(sleep)
        await timers.start((3, 5), 10, send)
        sleep.assert_awaited_once_with(600)
        send.assert_awaited_once_with("Время вышло!")
        self.assertFalse(timers.active)

    async def test_replacement(self):
        gate, send = asyncio.Event(), AsyncMock()
        timers = Timers(lambda _: gate.wait())
        first = timers.start((3, 5), 10, send)
        other = timers.start((3, 6), 5, send)
        await asyncio.sleep(0)
        second = timers.start((3, 5), 2, send)
        await asyncio.sleep(0)
        self.assertIs(timers.active[3, 5], second)
        self.assertTrue(timers.cancel((3, 6)))
        gate.set()
        await asyncio.gather(first, other, second, return_exceptions=True)
        self.assertTrue(first.cancelled() and other.cancelled())
        send.assert_awaited_once()

    async def test_message(self):
        msg = SimpleNamespace(chat=SimpleNamespace(id=1), from_user=SimpleNamespace(id=2),
                              text="/timer 10m", answer=AsyncMock())
        with patch("timer_bot.timers", Timers()) as timers:
            await set_timer(msg)
            msg.answer.assert_awaited_once_with("Таймер на 10 минут установлен")
            await cancel_timer(msg)
            msg.answer.assert_awaited_with("Таймер отменён")
            self.assertFalse(timers.active)
