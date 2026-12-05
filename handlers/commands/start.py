from aiogram import Bot, Router
from aiogram.filters import Command
from aiogram.types import Message

from db import get_user, get_user_by_ref_code, save_user
from logic.format import format_number
from logic.ref import process_referral
from models import User
from utils.keyboards import start_kb
from utils.texts import WELCOME

router = Router(name="start_command")


async def handler_referral(
    message: Message, bot: Bot, new_user: User, text: str
) -> None:
    if "ref_" not in text:
        return

    ref_code = text.split("ref_")[1].split(" ")[0]

    if ref_code == new_user.ref_code:
        print("[REF] Отклонено: self-referral")
        return

    inviter = await get_user_by_ref_code(ref_code)
    if inviter is None:
        print(f"[REF] Ошибка: код {ref_code} не найден")
        return

    res = process_referral(new_user, inviter)
    if not res["ok"]:
        print(f"[REF] Ошибка: {res['error']}")

    await save_user(inviter)
    await save_user(new_user)

    if inviter.referral_count % 3 == 0:
        inviter_text = (
            "🔥 Вы пригласили <b>3-х друзей</b> и получаете бонус — <b>7 дней VIP!</b>"
        )
    else:
        inviter_text = (
            "🎉 По вашей ссылке зашел новый игрок!\n"
            f"Вам начислено <b>{format_number(res['inviter_reward'])}</b> монет."
        )

    try:
        await bot.send_message(
            chat_id=inviter.id,
            text=inviter_text,
            parse_mode="HTML",
        )
    except Exception:
        pass

    await message.reply(
        "🎉 Вы успешно зарегистрировались по реферальной ссылке!\n"
        f"Вам начислено <b>{format_number(res['new_user_reward'])}</b> монет.",
        parse_mode="HTML",
    )


@router.message(Command("start"))
async def show_start(message: Message, bot: Bot) -> None:
    user = await get_user(message.from_user.id) #type: ignore
    await handler_referral(message, bot, user, message.text or "")

    await message.answer(WELCOME, parse_mode="HTML", reply_markup=start_kb())