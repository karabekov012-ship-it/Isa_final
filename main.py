from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram import Bot, Dispatcher, Router, F
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
from aiogram.filters import Command
import asyncio
import logging
import storage
import config
import dify


class LeadStates(StatesGroup):
    waiting_for_name = State()
    waiting_for_phone = State()

bot = Bot(token=config.TOKEN)

dp = Dispatcher()
router = Router()



main_reply_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="▶️ Старт"), KeyboardButton(text="📚 История")],
        [KeyboardButton(text="📞 Оставить контакты"), KeyboardButton(text="ℹ️ Помощь")],
        [KeyboardButton(text="📊 Статистика")]
    ],
    resize_keyboard=True
)

about_inline_keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(text="📖 О проекте", callback_data="about_project"),
            InlineKeyboardButton(text="📞 Контакты", callback_data="contacts_info")
        ]
    ]
)



@router.message(Command("start"))
@router.message(F.text == "▶️ Старт")
async def cmd_start(message: Message):
    user_id = str(message.from_user.id)
    storage.get_user(user_id)
    storage.reset_user_conversation(user_id)

    welcome_text = (
        f"👋 Здравствуйте, {message.from_user.first_name}!\n\n"
        f"Добро пожаловать в финальный **AI Telegram Bot POCO**.\n"

    )
    await message.answer(welcome_text, parse_mode="Markdown", reply_markup=main_reply_keyboard)


@router.message(Command("help"))
@router.message(F.text == "ℹ️ Помощь")
async def cmd_help(message: Message):
    help_text = (
        "🤖 **Доступные команды бота:**\n\n"
        "🔹 /start — Перезапустить бота, сбросить контекст и открыть меню\n"
        "🔹 /history — Посмотреть последние сохраненные сообщения\n"
        "🔹 /clear — Очистить локальную историю переписки\n"
        "🔹 /stats — Просмотр вашей персональной статистики\n"
        "🔹 /about — Подробная информация о разработке\n\n"
        "✍️ Просто отправьте любой текст, чтобы поговорить с AI ассистентом!"
    )
    await message.answer(help_text, parse_mode="Markdown")


@router.message(Command("history"))
@router.message(F.text == "📚 История")
async def cmd_history(message: Message):
    user_id = str(message.from_user.id)
    user = storage.get_user(user_id)
    history = user.get("history", [])

    if not history:
        await message.answer("📭 Ваша история сообщений пока пуста.")
        return

    history_lines = ["📋 **Последние сообщения диалога:**\n"]
    for msg in history:
        role_label = "👤 Вы" if msg["role"] == "user" else "🤖 AI"
        time_label = f"🕒 {msg.get('time', '--:--')}"
        history_lines.append(f"{time_label} | {role_label}: {msg['text']}\n")

    await message.answer("\n".join(history_lines), parse_mode="Markdown")


@router.message(Command("clear"))
async def cmd_clear(message: Message):
    user_id = str(message.from_user.id)
    storage.clear_user_history(user_id)
    await message.answer("🧹 Локальная история сообщений успешно очищена!")


@router.message(Command("stats"))
@router.message(F.text == "📊 Статистика")
async def cmd_stats(message: Message):
    user_id = str(message.from_user.id)
    user = storage.get_user(user_id)
    stats = user.get("stats", {"messages_sent": 0, "dify_requests": 0})
    history_count = len(user.get("history", []))

    stats_text = (
        f"📊 **Ваша статистика использования:**\n\n"
        f"📩 Отправлено вами сообщений: *{stats.get('messages_sent', 0)}*\n"
        f"🚀 Запросов отправлено в AI Dify: *{stats.get('dify_requests', 0)}*\n"
        f"💾 Сообщений в текущей истории: *{history_count}"
    )
    await message.answer(stats_text, parse_mode="Markdown")


@router.message(Command("about"))
async def cmd_about(message: Message):
    await message.answer(
        "ℹ️ **О проекте:**\nРазработано в рамках финального проекта курса 'Aiogram + Dify'.\n",
        reply_markup=about_inline_keyboard,
        parse_mode="Markdown"
    )


@router.message(F.text == "📞 Оставить контакты")
async def start_leave_contacts(message: Message, state: FSMContext):
    await message.answer(
        "📝 **Заявка на обратную связь**\n\n"
        "Пожалуйста, введите ваше имя , чтобы наш HR-менеджер знал, как к вам обращаться:",
        reply_markup=ReplyKeyboardRemove()
    )
    await state.set_state(LeadStates.waiting_for_name)


@router.message(LeadStates.waiting_for_name)
async def process_lead_name(message: Message, state: FSMContext):
    name = message.text.strip()

    if len(name) < 2:
        await message.answer("⚠️ Имя слишком короткое. Введите, пожалуйста, имя :")
        return

    await state.update_data(lead_name=name)
    await message.answer(f"Спасибо, {name}! 📱 Теперь введите ваш номер телефона или юзернейм для связи:")
    await state.set_state(LeadStates.waiting_for_phone)


@router.message(LeadStates.waiting_for_phone)
async def process_lead_phone(message: Message, state: FSMContext):
    phone = message.text.strip()

    if len(phone) < 5:
        await message.answer("⚠️ Введите корректные контактные данные:")
        return

    fsm_data = await state.get_data()
    name = fsm_data.get("lead_name")

    user_id = str(message.from_user.id)
    storage.save_registration_data(user_id, name, phone)

    await state.clear()

    thanks_text = (
        f"✨ **Отлично, заявка принята!**\n\n"
        f"HR-менеджер компании ПОКО свяжется с вами по указанным контактам:\n"
        f"👤 Имя: *{name}*\n"
        f"📞 Контакт: *{phone}*\n\n"
        f"Вы можете продолжить общение с ИИ-ассистентом в обычном режиме."
    )
    await message.answer(thanks_text, parse_mode="Markdown", reply_markup=main_reply_keyboard)




@router.message(F.sticker)
async def process_sticker(message: Message):
    await message.answer("Спасибо за стикер 😊")



@router.message(F.text)
async def handle_text_message(message: Message):
    user_id = str(message.from_user.id)
    user_text = message.text

    storage.increment_stat(user_id, "messages_sent")
    storage.add_to_history(user_id, "user", user_text)

    user_data = storage.get_user(user_id)
    current_conv_id = user_data.get("conversation_id", "")

    thinking_message = await message.answer('⏳ Думаю ...')

    storage.increment_stat(user_id, "dify_requests")
    ai_response, new_conv_id = dify.send_message_to_dify(user_text, user_id, current_conv_id)

    if new_conv_id != current_conv_id:
        storage.update_conversation_id(user_id, new_conv_id)

    storage.add_to_history(user_id, "assistant", ai_response)

    await thinking_message.edit_text(ai_response)


@dp.callback_query(F.data == "about_project")
async def callback_about(callback_query):
    await callback_query.message.answer("🤖 Данный бот — это проект интеграции Aiogram 3 с ИИ-платформой Dify про HR асистента компании POCO.")
    await callback_query.answer()


@dp.callback_query(F.data == "contacts_info")
async def callback_contacts(callback_query):
    await callback_query.message.answer("📞 Техническая поддержка: ---")
    await callback_query.answer()

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s:%(name)s:%(message)s"
)


async def main():
    storage.load_data()
    dp.include_router(router)
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
