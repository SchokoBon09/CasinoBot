import asyncio
import random
import os
import json
from aiogram import Bot, Dispatcher, types,F
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from dotenv import load_dotenv


load_dotenv()
token = os.getenv("BOT_TOKEN")

bot = Bot(token=token)
dp = Dispatcher()


def load_users():
    try:
        with open("database.json", "r") as file:
            data = json.load(file)
            return {int(k): v for k, v in data.items()}
    except FileNotFoundError:
        return {}


def save_users():
    with open("database.json", "w") as file:
        json.dump(users, file)

users = load_users()

main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🎰 Слоты"), KeyboardButton(text="🎲 Кубик")],
        [KeyboardButton(text="🪙 Монетка"), KeyboardButton(text="💰 Баланс")]
    ],
    resize_keyboard=True
)


@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    user_id = message.from_user.id

    if user_id not in users:
        users[user_id] = 100
        save_users()
        await message.answer("Счет открыт! Баланс: 100", reply_markup=main_menu)
    else:
        await message.answer(f"Твой баланс: {users[user_id]}", reply_markup=main_menu)


@dp.message(Command("hack"))
async def cmd_admin_hack(message: types.Message):
    user_id = message.from_user.id

    admin_id = 5550165857

    if user_id != admin_id:

        await message.answer("⛔ Ошибка доступа! Ты не создатель этого казино.")
        return

    if user_id not in users:
        users[user_id] = 0

    users[user_id] += 5000
    save_users()

    await message.answer(f"👨‍💻 ДОСТУП РАЗРЕШЕН. Начислено 5000 монет! Текущий баланс: {users[user_id]}")


@dp.message(F.text == "💰 Баланс")
async def cmd_balance(message: types.Message):
    user_id = message.from_user.id

    if user_id not in users:
        await message.answer("У тебя нет счета! Нажми /start")
        return

    await message.answer(f"🏦 Твой текущий баланс: {users[user_id]} монет.")


@dp.message(F.text == "🪙 Монетка")
async def cmd_coin(message: types.Message):
    user_id = message.from_user.id

    if user_id not in users:
        await message.answer("Сначала нажми /start")
        return

    if users[user_id] < 10:
        await message.answer("Мало денег!")
        return

    users[user_id] -= 10


    variants = ["Орел", "Решка"]
    result = random.choice(variants)

    if result == "Орел":
        save_users()
        users[user_id] += 20
        await message.answer(f"Орел! 🦅 Выигрыш 20 монет. Баланс: {users[user_id]}")
    else:
        save_users()
        await message.answer(f"Решка. 📉 Ты проиграл. Баланс: {users[user_id]}")


@dp.message(F.text == "🎰 Слоты")
async def cmd_spin(message: types.Message):
    user_id = message.from_user.id

    if user_id not in users:
        await message.answer("У тебя нет счета! Нажми /start")
        return
    if users[user_id] < 10:
        await message.answer("Не хватает денег!")
        return
    users[user_id] = users[user_id] - 10


    icons = ["🍒", "🍋", "7️⃣", "💎"]

    reel1 = random.choice(icons)
    reel2 = random.choice(icons)
    reel3 = random.choice(icons)

    result_text = f"| {reel1} | {reel2} | {reel3} |"
    await message.answer(result_text)




    if reel1 == reel2 and reel2 == reel3:
        save_users()
        win = 100
        users[user_id] = users[user_id] + 100
        await message.answer(f"🎰 ДЖЕКПОТ!!! Ты выиграл {win} монет! Баланс: {users[user_id]}")


    elif reel1 == reel2 or reel2 == reel3 or reel1 == reel3:
        save_users()
        win = 20
        users[user_id] = users[user_id] + 20
        await message.answer(f"Неплохо! Две совпали. Выигрыш {win}. Баланс: {users[user_id]}")

    else:
        save_users()
        await message.answer(f"Эх, не повезло... Баланс: {users[user_id]}")


@dp.message(F.text == "🎲 Кубик")
async def cmd_dice(message: types.Message):
    user_id = message.from_user.id

    if user_id not in users:
        await message.answer("Нет счета! /start")
        return

    if users[user_id] < 10:
        await message.answer("Мало денег!")
        return
    users[user_id] -= 10


    dice_msg = await message.answer_dice(emoji="🎲")

    value = dice_msg.dice.value

    await asyncio.sleep(4)

    if value == 6:
        save_users()
        win = 50
        users[user_id] += win
        await message.answer(f"ШЕСТЕРКА! 🔥 Ты сорвал куш! +{win} монет.")
    elif value >= 4:
        save_users()
        win = 15
        users[user_id] += win
        await message.answer(f"Хороший бросок ({value}). Выигрыш: {win}")
    else:
        save_users()
        await message.answer(f"Слабовато ({value}). Попробуй еще.")

    await message.answer(f"Твой баланс: {users[user_id]}")


async def main():
    print("Бот запущен!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
