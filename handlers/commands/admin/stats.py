from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

import config
import db
from logic import format, time as time_logic
from utils.funcs import is_admin
from utils.texts import display_name

router = Router(name='stats')


@router.message(Command('stats'))
async def stats_handler(message: Message) -> None:
    if not is_admin(message.from_user.id):  # type: ignore
        return

    users = await db.get_all_users()
    if not users:
        await message.reply('📊 База данных пуста.')
        return

    now = time_logic.now()
    count_users = len(users)

    active = new = inactive = referred = 0
    total_balance = total_slots = busy_slots = total_upgrades = 0
    total_ground = 0.0
    max_balance = {'name': 'Нет', 'value': 0}
    top_ref = {'name': 'Нет', 'count': 0}
    vip_count = vip_time = 0

    for user in users:
        has_plant = any(s and (now - s.planted_at) < config.DAY for s in user.slots)
        is_active = (now - user.last_collection < config.DAY) or has_plant

        if is_active:
            active += 1
        if now - user.created_at < config.DAY:
            new += 1
        if not is_active and (now - user.created_at > config.DAY * 7):
            inactive += 1

        if user.referred_by:
            referred += 1
        if user.referral_count > top_ref['count']:
            top_ref = {'name': display_name(user), 'count': user.referral_count}

        total_balance += user.coin
        if user.coin > max_balance['value']:
            max_balance = {'name': display_name(user), 'value': user.coin}

        total_slots += len(user.slots)
        for slot in user.slots:
            if slot is None:
                continue
            busy_slots += 1
            crop = config.CROPS.get(slot.crop)
            if crop:
                avg = (crop['min_weight_kg'] + crop['max_weight_kg']) / 2
                total_ground += avg * crop['price_per_kg']

        total_upgrades += (
            user.upgrades.genetics + user.upgrades.selection
            + user.upgrades.agronomy + user.upgrades.land
        )

        if now < user.vip_until:
            vip_count += 1
            vip_time += user.vip_until - now

    avg_balance = round(total_balance / count_users)
    avg_slots = round(total_slots / count_users, 1)
    avg_vip = round(vip_time / vip_count) if vip_count else 0

    await message.reply(
        '<b>📊 Статистика бота</b>\n\n'
        '<i>👥 Игроки</i>\n'
        f'├ Всего: <b>{count_users}</b>\n'
        f'├ Активных за 24ч: <b>{active}</b>\n'
        f'├ Новых за 24ч: <b>{new}</b>\n'
        f'└ Спящих (7+ дней): <b>{inactive}</b>\n\n'
        '<i>🤝 Рефералы</i>\n'
        f'├ Пришло по ссылкам: <b>{referred}</b>\n'
        f'└ Топ реферер: <b>{top_ref["name"]}</b> ({top_ref["count"]} чел.)\n\n'
        '<i>💰 Экономика</i>\n'
        f'├ Суммарный баланс: <b>{format.format_short_number(total_balance)}</b>\n'
        f'├ Средний баланс: <b>{format.format_short_number(avg_balance)}</b>\n'
        f'├ Макс. баланс: <b>{format.format_short_number(max_balance["value"])}</b> ({max_balance["name"]})\n'
        f'├ В земле: <b>{format.format_short_number(round(total_ground))}</b>\n'
        f'└ Слотов занято: <b>{busy_slots}</b> / {total_slots} (в ср. {avg_slots})\n\n'
        '<i>🧪 Прогресс</i>\n'
        f'└ Куплено апгрейдов: <b>{total_upgrades}</b>\n\n'
        '<i>💎 VIP</i>\n'
        f'└ Активных: <b>{vip_count}</b> (ср. остаток: {format.format_short_time(avg_vip)})',
        parse_mode='HTML',
    )