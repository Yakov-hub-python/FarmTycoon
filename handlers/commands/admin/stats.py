from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

import config
import db
from logic import format, time as time_logic
from utils import texts
from utils.funcs import is_admin

DAY = 24 * 60 * 60

router = Router(name='stats')


@router.message(Command('stats'))
async def stats_handler(message: Message) -> None:
    '''Команда /stats — сводка по базе для админа.'''
    if not is_admin(message.from_user.id): #type: ignore
        return

    users = await db.get_all_users()
    count_users = len(users)
    now = time_logic.now()

    if count_users == 0:
        await message.reply('📊 База данных пуста.')
        return

    # ===== ИНИЦИАЛИЗАЦИЯ ПЕРЕМЕННЫХ =====
    active_users = 0
    new_users = 0
    inactive_users = 0
    referred_users = 0
    total_balance = 0
    total_slots = 0
    busy_slots = 0
    total_upgrades = 0
    total_in_ground_value = 0.0

    max_balance = {'name': 'Нет', 'value': 0}
    top_referrer = {'name': 'Нет', 'count': 0}

    count_vip = 0
    total_time_vip = 0

    # ===== ПРОХОД ПО БАЗЕ =====
    for user in users:
        # 1. Игроки (активен, если собирал бонус ИЛИ сажал за 24ч ИЛИ покупал апгрейд)
        has_recent_plant = any(
            s and (now - int(s.get('planted_at', 0)) < DAY) for s in user.slots
        )
        cooldowns = user.upgrade_cooldowns or {}
        has_recent_upgrade = any(cd > now for cd in cooldowns.values())
        is_recently_active = (now - user.last_collection < DAY) or has_recent_plant or has_recent_upgrade

        if is_recently_active:
            active_users += 1
        if now - user.created_at < DAY:
            new_users += 1
        if not is_recently_active and (now - user.created_at > DAY * 7):
            inactive_users += 1

        # 2. Рефералы
        if user.referred_by:
            referred_users += 1
        if user.referral_count > top_referrer['count']:
            top_referrer = {'name': texts.display_name(user), 'count': user.referral_count}

        # 3. Экономика (Баланс)
        total_balance += user.coin
        if user.coin > max_balance['value']:
            max_balance = {'name': texts.display_name(user), 'value': user.coin}

        # 4. Экономика (Грядки)
        total_slots += len(user.slots)
        for slot in user.slots:
            if slot is not None:
                busy_slots += 1
                crop = config.CROPS.get(str(slot.get('crop')))
                # Защита от NaN: у растения есть все нужные поля
                if crop and crop.get('min_weight_kg') and crop.get('max_weight_kg') and crop.get('price_per_kg'):
                    avg_weight = (crop['min_weight_kg'] + crop['max_weight_kg']) / 2
                    total_in_ground_value += avg_weight * crop['price_per_kg']

        # 5. Прогресс (Лаборатория)
        upgs = user.upgrades or {}
        total_upgrades += (
            upgs.get('genetics', 0) + upgs.get('selection', 0)
            + upgs.get('agronomy', 0) + upgs.get('land', 0)
        )

        # 6. VIP
        if now < user.vip_until:
            count_vip += 1
            total_time_vip += user.vip_until - now

    # ===== РАСЧЁТЫ =====
    avg_balance = round(total_balance / count_users)
    avg_slots = round(total_slots / count_users, 1)
    avg_left_vip = round(total_time_vip / count_vip) if count_vip > 0 else 0

    # Округляем стоимость земли: format_short_number ждёт целое
    rounded_in_ground_value = round(total_in_ground_value)

    # ===== ФОРМИРОВАНИЕ ТЕКСТА =====
    text = (
        '<b>📊 Статистика бота</b>\n\n'

        '<i>👥 Игроки</i>\n'
        f'├ Всего: <b>{count_users}</b>\n'
        f'├ Активных за 24ч: <b>{active_users}</b>\n'
        f'├ Новых за 24ч: <b>{new_users}</b>\n'
        f'└ Спящих (7+ дней): <b>{inactive_users}</b>\n\n'

        '<i>🤝 Рефералы</i>\n'
        f'├ Пришло по ссылкам: <b>{referred_users}</b>\n'
        f'└ Топ реферер: <b>{top_referrer["name"]}</b> ({top_referrer["count"]} чел.)\n\n'

        '<i>💰 Экономика</i>\n'
        f'├ Суммарный баланс: <b>{format.format_short_number(total_balance)}</b>\n'
        f'├ Средний баланс: <b>{format.format_short_number(avg_balance)}</b>\n'
        f'├ Макс. баланс: <b>{format.format_short_number(max_balance["value"])}</b> ({max_balance["name"]})\n'
        f'├ В земле (примерно): <b>{format.format_short_number(rounded_in_ground_value)}</b>\n'
        f'└ Слотов занято: <b>{busy_slots}</b> / {total_slots} (в среднем {avg_slots} на игрока)\n\n'

        '<i>🧪 Прогресс</i>\n'
        f'└ Куплено апгрейдов: <b>{total_upgrades}</b>\n\n'

        '<i>💎 VIP</i>\n'
        f'├ Активных VIP: <b>{count_vip}</b> (ср. остаток: <b>{format.format_short_time(avg_left_vip)}</b>)\n'
    )

    await message.reply(text, parse_mode='HTML')
