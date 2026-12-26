import datetime
import json
import os
import threading
import time
import telebot
from telebot import types

# ================= НАСТРОЙКИ =================
BOT_TOKEN = "9087896436:AAEJK8VRPtrBQid-yzlEK19blRUxJ0dji3M"
USERS_FILE = "users.json"
TZ = datetime.timezone(datetime.timedelta(hours=10))  # Уссурийск / Владивосток (UTC+10)
NOTIFY_HOUR = 7    # Во сколько слать утреннюю рассылку
NOTIFY_MINUTE = 0
# =============================================

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")

BELLS = {
    1: ("08:00", "08:40"),
    2: ("08:50", "09:30"),
    3: ("09:45", "10:25"),
    4: ("10:40", "11:20"),
    5: ("11:35", "12:15"),
    6: ("12:20", "13:00"),
    7: ("13:05", "13:45"),
    8: ("13:50", "14:30"),
}

SCHEDULES = {
    "phys": {
        "title": "Профиль Физика 1 группа",
        "days": {
            0: {
                "name": "Понедельник",
                "lessons": [
                    (1, "Классный час", ""),
                    (2, "Алгебра", "308"),
                    (3, "Русский язык", "304"),
                    (4, "Английский язык", "311/315"),
                    (5, "История", "307"),
                    (6, "Литература", "304"),
                    (7, "Обществознание", "307"),
                    (8, "Физика", "201"),
                ],
            },
            1: {
                "name": "Вторник",
                "lessons": [
                    (1, "Геометрия", "308"),
                    (2, "Физика", "201"),
                    (3, "Литература", "304"),
                    (4, "Русский язык", "304"),
                    (5, "ВИС", "308"),
                    (6, "Информатика", "303"),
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
                    (7, "Физика", "201"),
                ],
            },
            3: {
                "name": "Четверг",
                "lessons": [
                    (1, "Классный час", "308"),
                    (2, "Биология", "110"),
                    (3, "Физика", "201"),
                    (4, "Физика", "201"),
                    (5, "Английский язык", "311/315"),
                    (6, "Геометрия", "308"),
                    (7, "Химия", "110"),
                ],
            },
            4: {
                "name": "Пятница",
                "lessons": [
                    (1, "Физика", "201"),
                    (2, "ОБЗР", "305"),
                    (3, "Алгебра", "308"),
                    (4, "Алгебра", "308"),
                    (5, "Английский язык", "311/315"),
                    (6, "Физкультура", ""),
                    (7, "Обществознание", "307"),
                ],
            },
        },
    },
    "info": {
        "title": "Профиль Информатика 2 группа",
        "days": {
            0: {
                "name": "Понедельник",
                "lessons": [
                    (1, "Классный час", ""),
                    (2, "Алгебра", "308"),
                    (3, "Русский язык", "304"),
                    (4, "Английский язык", "311/315"),
                    (5, "История", "307"),
                    (6, "Литература", "304"),
                    (7, "Обществознание", "307"),
                ],
            },
            1: {
                "name": "Вторник",
                "lessons": [
                    (1, "Геометрия", "308"),
                    (2, "Информатика", "303"),
                    (3, "Литература", "304"),
                    (4, "Русский язык", "304"),
                    (5, "ВИС", "308"),
                    (6, "Физика", "201"),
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
                    (7, "Информатика", "303"),
                ],
            },
            3: {
                "name": "Четверг",
                "lessons": [
                    (1, "Классный час", "308"),
                    (2, "Биология", "110"),
                    (3, "Информатика", "303"),
                    (4, "Информатика", "303"),
                    (5, "Английский язык", "311/315"),
                    (6, "Геометрия", "308"),
                    (7, "Химия", "110"),
                    (8, "Физика", "201"),
                ],
            },
            4: {
                "name": "Пятница",
                "lessons": [
                    (1, "Информатика", "303"),
                    (2, "ОБЗР", "305"),
                    (3, "Алгебра", "308"),
                    (4, "Алгебра", "308"),
                    (5, "Английский язык", "311/315"),
                    (6, "Физкультура", ""),
                    (7, "Обществознание", "307"),
                ],
            },
        },
    },
}


# ---------- Хранение пользователей ----------
def load_users() -> dict:
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_users(users: dict):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=2)


def get_user_data(user_id: int):
    users = load_users()
    data = users.get(str(user_id))
    if isinstance(data, str):
        return {"group": data, "notify": False}
    return data


def set_user_group(user_id: int, group: str):
    users = load_users()
    uid = str(user_id)
    current = get_user_data(user_id) or {"notify": False}
    current["group"] = group
    users[uid] = current
    save_users(users)


def toggle_user_notify(user_id: int) -> bool:
    users = load_users()
    uid = str(user_id)
    current = get_user_data(user_id)
    if not current:
        return False
    current["notify"] = not current.get("notify", False)
    users[uid] = current
    save_users(users)
    return current["notify"]


# ---------- Клавиатуры ----------
def get_main_kb():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row("⏱ Сейчас", "📅 Сегодня")
    kb.row("⏭ Завтра", "🗓 Вся неделя")
    kb.row("🔔 Звонки", "🔄 Сменить группу")
    kb.row("📬 Рассылка в 7:00")
    return kb


def get_group_kb():
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("⚛️ Физика (1 группа)", callback_data="set_group:phys"))
    kb.add(types.InlineKeyboardButton("💻 Информатика (2 группа)", callback_data="set_group:info"))
    return kb


# ---------- Вспомогательные функции ----------
def to_minutes(hhmm: str) -> int:
    h, m = map(int, hhmm.split(":"))
    return h * 60 + m


def format_minutes_left(mins: int) -> str:
    if mins < 60:
        return f"{mins} мин."
    h, m = divmod(mins, 60)
    return f"{h} ч. {m} мин." if m else f"{h} ч."


def format_day(group: str, weekday: int) -> str:
    days = SCHEDULES[group]["days"]
    if weekday not in days:
        day_name = "Суббота" if weekday == 5 else "Воскресенье"
        return f"<b>{day_name}</b>\nВыходной, уроков нет."

    day = days[weekday]
    lines = [f"<b>{day['name']} ({SCHEDULES[group]['title']})</b>\n"]
    for num, subject, room in day["lessons"]:
        start, end = BELLS[num]
        room_str = f" — каб. {room}" if room else ""
        lines.append(f"{num}. <b>{subject}</b>{room_str}\n    {start}–{end}")
    return "\n".join(lines)


def format_bells() -> str:
    lines = ["<b>🔔 Расписание звонков</b>\n"]
    for num, (start, end) in BELLS.items():
        lines.append(f"{num}. {start} – {end}")
    return "\n".join(lines)


def get_current_status(group: str) -> str:
    now = datetime.datetime.now(TZ)
    weekday = now.weekday()
    now_str = now.strftime("%H:%M")
    now_min = now.hour * 60 + now.minute

    days = SCHEDULES[group]["days"]
    if weekday not in days:
        day_name = "Суббота" if weekday == 5 else "Воскресенье"
        return f"<b>⏱ Сейчас ({now_str})</b>\nСегодня {day_name.lower()}, выходной."

    lessons = days[weekday]["lessons"]
    first_num = lessons[0][0]
    last_num = lessons[-1][0]
    first_start = to_minutes(BELLS[first_num][0])
    last_end = to_minutes(BELLS[last_num][1])

    if now_min < first_start:
        left = first_start - now_min
        _, subj, room = lessons[0]
        room_str = f" (каб. {room})" if room else ""
        return (
            f"<b>⏱ Сейчас ({now_str})</b>\n"
            f"Уроки ещё не начались.\n\n"
            f"Первый урок: <b>{subj}</b>{room_str}\n"
            f"Начало в {BELLS[first_num][0]} (через {format_minutes_left(left)})."
        )

    if now_min >= last_end:
        return (
            f"<b>⏱ Сейчас ({now_str})</b>\n"
            f"Уроки на сегодня закончились.\n"
            f"Последний закончился в {BELLS[last_num][1]}."
        )

    for idx, (num, subj, room) in enumerate(lessons):
        start_s, end_s = BELLS[num]
        start_m = to_minutes(start_s)
        end_m = to_minutes(end_s)
        room_str = f" (каб. {room})" if room else ""

        if start_m <= now_min < end_m:
            left = end_m - now_min
            text = (
                f"<b>⏱ Сейчас ({now_str}) — {num} урок</b>\n"
                f"<b>{subj}</b>{room_str}\n"
                f"Конец в {end_s} (осталось {format_minutes_left(left)})."
            )
            if idx + 1 < len(lessons):
                next_num, next_subj, next_room = lessons[idx + 1]
                next_room_str = f" (каб. {next_room})" if next_room else ""
                text += f"\n\nДальше: {next_num}. {next_subj}{next_room_str}"
            return text

        if idx + 1 < len(lessons):
            next_num, next_subj, next_room = lessons[idx + 1]
            next_start_s, _ = BELLS[next_num]
            next_start_m = to_minutes(next_start_s)
            if end_m <= now_min < next_start_m:
                left = next_start_m - now_min
                next_room_str = f" (каб. {next_room})" if next_room else ""
                return (
                    f"<b>⏱ Сейчас ({now_str}) — перемена</b>\n"
                    f"До следующего урока осталось <b>{format_minutes_left(left)}</b>.\n\n"
                    f"Следующий ({next_num} урок): <b>{next_subj}</b>{next_room_str}\n"
                    f"Начало в {next_start_s}."
                )

    return f"<b>⏱ Сейчас ({now_str})</b>\nНе удалось определить статус."


# ---------- Фоновая утренняя рассылка ----------
def morning_scheduler():
    last_sent_date = None
    while True:
        now = datetime.datetime.now(TZ)
        today_str = now.strftime("%Y-%m-%d")
        if (
            now.weekday() < 5
            and now.hour == NOTIFY_HOUR
            and now.minute == NOTIFY_MINUTE
            and last_sent_date != today_str
        ):
            last_sent_date = today_str
            users = load_users()
            for uid, data in users.items():
                if isinstance(data, dict) and data.get("notify"):
                    group = data.get("group")
                    if group in SCHEDULES:
                        try:
                            text = "<b>Доброе утро! Расписание на сегодня:</b>\n\n" + format_day(group, now.weekday())
                            bot.send_message(int(uid), text)
                        except Exception as e:
                            print(f"Ошибка рассылки {uid}: {e}")
        time.sleep(30)


# ---------- Обработчики ----------
@bot.message_handler(commands=["start"])
def cmd_start(message):
    data = get_user_data(message.from_user.id)
    if not data or not data.get("group"):
        bot.send_message(
            message.chat.id,
            "<b>Расписание 10 «А»</b>\nВыбери свой профиль:",
            reply_markup=get_group_kb(),
        )
    else:
        group = data["group"]
        bot.send_message(
            message.chat.id,
            f"<b>Расписание 10 «А»</b>\n{SCHEDULES[group]['title']}",
            reply_markup=get_main_kb(),
        )


@bot.callback_query_handler(func=lambda call: call.data.startswith("set_group:"))
def cb_set_group(call):
    group = call.data.split(":")[1]
    set_user_group(call.from_user.id, group)
    bot.edit_message_text(
        f"Выбрано: <b>{SCHEDULES[group]['title']}</b>",
        call.message.chat.id,
        call.message.message_id,
    )
    bot.send_message(
        call.message.chat.id,
        "Пользуйся кнопками ниже:",
        reply_markup=get_main_kb(),
    )
    bot.answer_callback_query(call.id)


@bot.message_handler(func=lambda m: m.text == "🔄 Сменить группу")
def change_group(message):
    bot.send_message(message.chat.id, "Выбери свой профиль:", reply_markup=get_group_kb())


@bot.message_handler(func=lambda m: m.text == "📬 Рассылка в 7:00")
def cmd_toggle_notify(message):
    data = get_user_data(message.from_user.id)
    if not data or not data.get("group"):
        bot.send_message(message.chat.id, "Сначала выбери профиль:", reply_markup=get_group_kb())
        return
    enabled = toggle_user_notify(message.from_user.id)
    if enabled:
        bot.send_message(
            message.chat.id,
            "✅ Утренняя рассылка <b>включена</b>!\nБуду присылать расписание по будням в 07:00.",
        )
    else:
        bot.send_message(message.chat.id, "🔕 Утренняя рассылка <b>выключена</b>.")


@bot.message_handler(func=lambda m: m.text == "⏱ Сейчас")
def show_now(message):
    data = get_user_data(message.from_user.id)
    if not data or not data.get("group"):
        bot.send_message(message.chat.id, "Сначала выбери профиль:", reply_markup=get_group_kb())
        return
    bot.send_message(message.chat.id, get_current_status(data["group"]))


@bot.message_handler(func=lambda m: m.text == "📅 Сегодня")
def show_today(message):
    data = get_user_data(message.from_user.id)
    if not data or not data.get("group"):
        bot.send_message(message.chat.id, "Сначала выбери профиль:", reply_markup=get_group_kb())
        return
    today = datetime.datetime.now(TZ).weekday()
    bot.send_message(message.chat.id, format_day(data["group"], today))


@bot.message_handler(func=lambda m: m.text == "⏭ Завтра")
def show_tomorrow(message):
    data = get_user_data(message.from_user.id)
    if not data or not data.get("group"):
        bot.send_message(message.chat.id, "Сначала выбери профиль:", reply_markup=get_group_kb())
        return
    tomorrow = (datetime.datetime.now(TZ) + datetime.timedelta(days=1)).weekday()
    bot.send_message(message.chat.id, format_day(data["group"], tomorrow))


@bot.message_handler(func=lambda m: m.text == "🗓 Вся неделя")
def show_week(message):
    data = get_user_data(message.from_user.id)
    if not data or not data.get("group"):
        bot.send_message(message.chat.id, "Сначала выбери профиль:", reply_markup=get_group_kb())
        return
    parts = [format_day(data["group"], d) for d in range(5)]
    bot.send_message(message.chat.id, "\n\n".join(parts))


@bot.message_handler(func=lambda m: m.text == "🔔 Звонки")
def show_bells(message):
    bot.send_message(message.chat.id, format_bells())


if __name__ == "__main__":
    threading.Thread(target=morning_scheduler, daemon=True).start()
    print("Бот запущен...")
    bot.infinity_polling(skip_pending=True)
