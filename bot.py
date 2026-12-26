import asyncio
import datetime
import os
from aiohttp import web
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton

# Токен берётся из переменной окружения на хостинге,
# либо вставь его прямо вместо "ВСТАВЬ_СЮДА_ТОКЕН" для теста на ПК.
BOT_TOKEN = os.getenv("BOT_TOKEN", "ВСТАВЬ_СЮДА_ТОКЕН")

BELLS = {
    1: "8:00 - 8:40",
    2: "8:50 - 9:30",
    3: "9:45 - 10:25",
    4: "10:40 - 11:20",
    5: "11:35 - 12:15",
    6: "12:20 - 13:00",
    7: "13:05 - 13:45",
    8: "13:50 - 14:30",
}

SCHEDULE = {
    0: {
        "name": "Понедельник",
        "lessons": [
            (1, "Классный час", ""),
            (2, "Алгебра", "308"),
            (3, "Русский язык", "304"),
            (4, "Английский язык", "311 / 315"),
            (5, "История", "307"),
            (6, "Литература", "304"),
            (7, "Обществознание", "307"),
        ],
    },
    1: {
        "name": "Вторник",
        "lessons": [
            (1, "Геометрия", "308"),
            (2, "Информатика₂", "303"),
            (3, "Литература", "304"),
            (4, "Русский язык", "304"),
            (5, "ВИС (Вероятность и статистика)", "308"),
            (6, "Физика₂", "201"),
            (7, "География", "108"),
        ],
    },
    2: {
        "name": "Среда",
        "lessons": [
            (1, "Алгебра", "308"),
            (2, "Геометрия", "308"),
            (3, "История", "307"),
            (4, "Русский язык", "304"),
            (5, "Литература", "304"),
            (6, "Физкультура", ""),
            (7, "Информатика₂", "303"),
        ],
    },
    3: {
        "name": "Четверг",
        "lessons": [
            (1, "Классный час", "308"),
            (2, "Биология", "110"),
            (3, "Информатика₂", "303"),
            (4, "Информатика₂", "303"),
            (5, "Английский язык", "311 / 315"),
            (6, "Геометрия", "308"),
            (7, "Химия", "110"),
            (8, "Физика₂", "201"),
        ],
    },
    4: {
        "name": "Пятница",
        "lessons": [
            (1, "Информатика₂", "303"),
            (2, "ОБЗР", "305"),
            (3, "Алгебра", "308"),
            (4, "Алгебра", "308"),
            (5, "Английский язык", "311 / 315"),
            (6, "Физкультура", ""),
            (7, "Обществознание", "307"),
        ],
    },
}

keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📅 Сегодня"), KeyboardButton(text="⏭ Завтра")],
        [KeyboardButton(text="🗓 Вся неделя"), KeyboardButton(text="🔔 Звонки")],
    ],
    resize_keyboard=True,
)


def format_day(weekday: int) -> str:
    if weekday not in SCHEDULE:
        day_name = "Суббота" if weekday == 5 else "Воскресенье"
        return f"<b>{day_name}</b>\n\nВыходной, уроков нет!"

    day = SCHEDULE[weekday]
    lines = [f"<b>{day['name']} (10 «А», 2 группа)</b>\n"]
    for num, subject, room in day["lessons"]:
        bell = BELLS.get(num, "")
        room_str = f" — <i>каб. {room}</i>" if room else ""
        lines.append(f"{num}. <b>{subject}</b>{room_str}\n    🕒 {bell}")
    return "\n".join(lines)


def format_bells() -> str:
    lines = ["<b>🔔 Расписание звонков</b>\n"]
    for num, time_range in BELLS.items():
        lines.append(f"{num}. {time_range}")
    return "\n".join(lines)


bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


@dp.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        "Привет! Это бот с расписанием 10 «А» (2 группа).\nВыбирай кнопку ниже:",
        reply_markup=keyboard,
    )


@dp.message(F.text == "📅 Сегодня")
async def show_today(message: Message):
    # UTC+10 (Уссурийск / Владивосток)
    tz = datetime.timezone(datetime.timedelta(hours=10))
    today = datetime.datetime.now(tz).weekday()
    await message.answer(format_day(today), parse_mode="HTML")


@dp.message(F.text == "⏭ Завтра")
async def show_tomorrow(message: Message):
    tz = datetime.timezone(datetime.timedelta(hours=10))
    tomorrow = (datetime.datetime.now(tz) + datetime.timedelta(days=1)).weekday()
    await message.answer(format_day(tomorrow), parse_mode="HTML")


@dp.message(F.text == "🗓 Вся неделя")
async def show_week(message: Message):
    parts = [format_day(d) for d in range(5)]
    await message.answer("\n\n".join(parts), parse_mode="HTML")


@dp.message(F.text == "🔔 Звонки")
async def show_bells(message: Message):
    await message.answer(format_bells(), parse_mode="HTML")


# Мини-сервер для бесплатного хостинга (чтобы Render видел открытый порт)
async def handle_health(request):
    return web.Response(text="Bot is running!")


async def start_web_server():
    app = web.Application()
    app.router.add_get("/", handle_health)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.getenv("PORT", 8080))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()


async def main():
    await start_web_server()
    print("Бот запущен...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())