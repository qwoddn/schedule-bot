import os
import telebot
from flask import Flask, request
from datetime import datetime, timedelta
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

TOKEN = os.environ.get("BOT_TOKEN") # Токен будет храниться в настройках Koyeb
bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)

# ═══════════════════════════════════════════════════════
# РАСПИСАНИЕ
# ═══════════════════════════════════════════════════════
SCHEDULE = {
"пн": [
(1, "Разговоры о важном", "8:00–8:40"),
(3, "История (каб. 20)", "9:40–10:20"),
(4, "Геометрия (каб. 33)", "10:30–11:10"),
(5, "Литература (каб. 19)", "11:20–12:00"),
(6, "Алгебра (каб. 33)", "12:10–12:50"),
(7, "Обществознание (каб. 20)", "13:00–13:40"),
(8, "Ин. язык (каб. 35/30)", "13:45–14:25"),
],
"вт": [
(1, "Ин. язык (30) / Информатика (21)", "8:00–8:40"),
(2, "Вероятность и статистика (33)", "8:50–9:30"),
(3, "География (15)", "9:40–10:20"),
(4, "Ин. язык / Информатика", "10:30–11:10"),
(5, "Обществознание (20)", "11:20–12:00"),
(6, "Физкультура", "12:10–12:50"),
(7, "Физика", "13:00–13:40"),
],
"ср": [
(4, "Биология (каб. 17)", "10:30–11:10"),
(5, "Русский язык (каб. 19)", "11:20–12:00"),
(6, "Физкультура", "12:10–12:50"),
(7, "Обществознание (каб. 20)", "13:00–13:40"),
(8, "Химия (каб. 17)", "13:45–14:25"),
(9, "Алгебра (каб. 33)", "14:30–15:10"),
],
"чт": [
(3, "История (каб. 20)", "9:40–10:20"),
(4, "Обществознание (каб. 20)", "10:30–11:10"),
(5, "Геометрия (каб. 33)", "11:20–12:00"),
(6, "Физика", "12:10–12:50"),
(7, "Литература (каб. 19)", "13:00–13:40"),
(8, "Физкультура", "13:45–14:25"),
(9, "Алгебра (каб. 33)", "14:30–15:10"),
],
"пт": [
(3, "Литература (каб. 19)", "9:40–10:20"),
(4, "ОБЗР (каб. 28)", "10:30–11:10"),
(5, "Химия (каб. 17)", "11:20–12:00"),
(6, "Русский язык (каб. 19)", "12:10–12:50"),
(7, "Ин. язык (каб. 35/30)", "13:00–13:40"),
(8, "Биология (каб. 17)", "13:45–14:25"),
(9, "Алгебра (каб. 33)", "14:30–15:10"),
],
"сб": [],
"вс": [],
}

DAY_NAMES_FULL = {
"пн": "Понедельник",
"вт": "Вторник",
"ср": "Среда",
"чт": "Четверг",
"пт": "Пятница",
"сб": "Суббота",
"вс": "Воскресенье",
}

# ═══════════════════════════════════════════════════════
# ЛОГИКА БОТА
# ═══════════════════════════════════════════════════════
def day_key(date: datetime) -> str:
return ["пн", "вт", "ср", "чт", "пт", "сб", "вс"][date.weekday()]

def format_schedule(date: datetime, title: str) -> str:
key = day_key(date)
lessons = SCHEDULE.get(key, [])
header = f"📅 <b>{title}: {DAY_NAMES_FULL[key]}, {date.strftime('%d.%m')}</b>\n\n"
if not lessons:
return header + "🎉 Выходной — уроков нет!"
lines = []
for lesson in lessons:
if len(lesson) == 3:
num, subj, time = lesson
lines.append(f"{num}. <b>{subj}</b> <i>{time}</i>")
else:
num, subj = lesson
lines.append(f"{num}. <b>{subj}</b>")
return header + "\n".join(lines)

def main_keyboard() -> InlineKeyboardMarkup:
kb = InlineKeyboardMarkup(row_width=2)
kb.add(
InlineKeyboardButton("📌 Сегодня", callback_data="day|today"),
InlineKeyboardButton("⏭ Завтра", callback_data="day|tomorrow"),
)
return kb

@bot.message_handler(commands=['start', 'help'])
def cmd_start(message):
bot.send_message(
message.chat.id,
"Привет! Жми кнопку — пришлю расписание на сегодня или завтра.",
reply_markup=main_keyboard(),
parse_mode="HTML",
)

@bot.callback_query_handler(func=lambda c: c.data.startswith("day|"))
def on_button(c):
when = c.data.split("|")[1]
date = datetime.now() if when == "today" else datetime.now() + timedelta(days=1)
title = "Сегодня" if when == "today" else "Завтра"
bot.answer_callback_query(c.id)
bot.send_message(
c.message.chat.id,
format_schedule(date, title),
parse_mode="HTML",
)

# ═══════════════════════════════════════════════════════
# ВЕБ-СЕРВЕР ДЛЯ KOYEB (webhook)
# ═══════════════════════════════════════════════════════
@app.route(f"/{TOKEN}", methods=["POST"])
def webhook():
if request.headers.get("content-type") == "application/json":
update = telebot.types.Update.de_json(request.get_data().decode("utf-8"))
bot.process_new_updates([update])
return "!", 200
return "forbidden", 403

@app.route("/")
def health():
return "ok", 200

if __name__ == "__main__":
bot.remove_webhook()
url = os.environ.get("KOYEB_PUBLIC_URL")
if url:
bot.set_webhook(url=f"{url}/{TOKEN}")
app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
