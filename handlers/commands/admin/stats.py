import logging
from collections import Counter

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

import config
import db
from logic import format, time as time_logic
from utils.funcs import is_admin
from utils.texts import display_name

logger = logging.getLogger(__name__)
router = Router(name='stats')

UPGRADE_LABELS = (
    ('Генетика', 'genetics'),
    ('Селекция', 'selection'),
    ('Агрономия', 'agronomy'),
    ('Земля', 'land'),
    ('Оптовик', 'wholesale'),
    ('Антидот', 'antidote'),
    ('Агроном-эксперт', 'agronomist_expert'),
    ('Торговый агент', 'trade_agent'),
)
UPGRADE_NAMES = {key: label for label, key in UPGRADE_LABELS}


def _crop_name(key: str) -> str:
    crop = config.CROPS.get(key, {})
    name = crop.get('name') if isinstance(crop, dict) else None
    return name or key


def _counter_line(counter: Counter, limit: int = 3) -> str:
    """«grape ×20, crystalFruit ×1» или «—», если пусто."""
    if not counter:
        return '—'
    return ', '.join(f'{name} ×{cnt}' for name, cnt in counter.most_common(limit))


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

    active = new = inactive = referred = planted = 0
    total_balance = total_slots = busy_slots = 0
    total_ground = 0.0
    max_balance = {'name': 'Нет', 'value': 0}
    top_ref = {'name': 'Нет', 'count': 0}
    vip_count = vip_time = 0

    crop_counter: Counter = Counter()
    best_crop_counter: Counter = Counter()
    mutation_counter: Counter = Counter()
    title_counter: Counter = Counter()

    upgrades_total = {key: 0 for _, key in UPGRADE_LABELS}
    upgrades_sum = 0

    records_sum = 0
    max_record = {'name': 'Нет', 'value': 0}
    max_weight = {'name': 'Нет', 'value': 0.0}
    weight_sum = 0.0
    weight_count = 0

    streak_sum = 0
    streak_players = 0
    best_streak = {'name': 'Нет', 'value': 0}

    case_fails = 0
    free_cases_24h = 0
    remind_on = 0
    straw_hat = 0
    promo_usages = 0
    promo_counter: Counter = Counter()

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
        if any(s is not None for s in user.slots):
            planted += 1
        for slot in user.slots:
            if slot is None:
                continue
            busy_slots += 1
            crop_counter[slot.crop] += 1
            crop = config.CROPS.get(slot.crop)
            if crop:
                avg = (crop['min_weight_kg'] + crop['max_weight_kg']) / 2
                total_ground += avg * crop['price_per_kg']

        for _, key in UPGRADE_LABELS:
            val = getattr(user.upgrades, key, 0)
            upgrades_total[key] += val
            upgrades_sum += val

        best_harvest = user.stats.best_harvest or 0
        records_sum += best_harvest
        if best_harvest > max_record['value']:
            max_record = {'name': display_name(user), 'value': best_harvest}
        if user.stats.best_crop:
            best_crop_counter[user.stats.best_crop] += 1
        if user.stats.best_mutation:
            mutation_counter[user.stats.best_mutation] += 1

        best_weight = user.stats.best_weight or 0
        if best_weight > max_weight['value']:
            max_weight = {'name': display_name(user), 'value': best_weight}
        if best_weight:
            weight_sum += best_weight
            weight_count += 1

        if user.streak_days:
            streak_sum += user.streak_days
            streak_players += 1
        if user.streak_best > best_streak['value']:
            best_streak = {'name': display_name(user), 'value': user.streak_best}

        if now < user.vip_until:
            vip_count += 1
            vip_time += user.vip_until - now

        case_fails += user.case_fail_count or 0
        if user.last_free_case and now - user.last_free_case < config.DAY:
            free_cases_24h += 1
        if user.remind_enabled:
            remind_on += 1
        if user.straw_hat:
            straw_hat += 1

        promo_usages += len(user.used_promos or [])
        for code in user.used_promos or []:
            promo_counter[code] += 1
        if user.active_title:
            title_counter[user.active_title] += 1

    avg_balance = round(total_balance / count_users)
    avg_slots = round(total_slots / count_users, 1)
    avg_vip = round(vip_time / vip_count) if vip_count else 0
    avg_ups = round(upgrades_sum / count_users, 1)
    avg_streak = round(streak_sum / streak_players, 1) if streak_players else 0
    avg_weight = round(weight_sum / weight_count, 2) if weight_count else 0

    top_upgrade = max(upgrades_total, key=lambda k: upgrades_total[k]) if upgrades_sum else None
    top_upgrade_text = (
        f'{UPGRADE_NAMES[top_upgrade]} ({upgrades_total[top_upgrade]})'
        if top_upgrade else '—'
    )

    upgrade_lines = '\n'.join(
        f'├ {label}: <b>{upgrades_total[key]}</b>'
        for label, key in UPGRADE_LABELS
    )

    await message.reply(
        '<b>📊 СТАТИСТИКА БОТА</b>\n\n'
        'Сводка по текущему состоянию базы.\n\n'

        '━━━━━━━━━━━━━━━━━━━━\n'
        '<b>👥 Игроки</b>\n'
        '━━━━━━━━━━━━━━━━━━━━\n'
        f'├ Всего: <b>{count_users}</b>\n'
        f'├ Активных за 24ч: <b>{active}</b>\n'
        f'├ Новых за 24ч: <b>{new}</b>\n'
        f'├ С посадками: <b>{planted}</b>\n'
        f'└ Спящих (7+ дней): <b>{inactive}</b>\n\n'

        '━━━━━━━━━━━━━━━━━━━━\n'
        '<b>🤝 Рефералы</b>\n'
        '━━━━━━━━━━━━━━━━━━━━\n'
        f'├ Пришло по ссылкам: <b>{referred}</b>\n'
        f'└ Топ реферер: <b>{top_ref["name"]}</b> ({top_ref["count"]} чел.)\n\n'

        '━━━━━━━━━━━━━━━━━━━━\n'
        '<b>💰 Экономика</b>\n'
        '━━━━━━━━━━━━━━━━━━━━\n'
        f'├ Суммарный баланс: <b>{format.format_short_number(total_balance)}</b>\n'
        f'├ Средний баланс: <b>{format.format_short_number(avg_balance)}</b>\n'
        f'├ Макс. баланс: <b>{format.format_short_number(max_balance["value"])}</b> ({max_balance["name"]})\n'
        f'└ Слотов занято: <b>{busy_slots}</b> / {total_slots} (в ср. {avg_slots})\n\n'

        '━━━━━━━━━━━━━━━━━━━━\n'
        '<b>🌱 Посадки</b>\n'
        '━━━━━━━━━━━━━━━━━━━━\n'
        f'├ В земле: <b>{format.format_short_number(round(total_ground))}</b>\n'
        f'├ Популярные культуры: {_counter_line(Counter({_crop_name(k): v for k, v in crop_counter.items()}))}\n'
        f'└ Лучшие рекордные культуры: {_counter_line(best_crop_counter)}\n\n'

        '━━━━━━━━━━━━━━━━━━━━\n'
        f'<b>🧪 Прокачка (всего {upgrades_sum}, ср. {avg_ups}/игрок)</b>\n'
        '━━━━━━━━━━━━━━━━━━━━\n'
        + upgrade_lines
        + f'\n└ Топ апгрейд: <b>{top_upgrade_text}</b>\n\n'

        '━━━━━━━━━━━━━━━━━━━━\n'
        '<b>🏆 Рекорды</b>\n'
        '━━━━━━━━━━━━━━━━━━━━\n'
        f'├ Сумма рекордов урожая: <b>{format.format_short_number(records_sum)}</b>\n'
        f'├ Лучший рекорд: <b>{format.format_short_number(max_record["value"])}</b> ({max_record["name"]})\n'
        f'├ Мутации: {_counter_line(mutation_counter)}\n'
        f'├ Лучший вес: <b>{round(max_weight["value"], 2)} кг</b> ({max_weight["name"]})\n'
        f'└ Средний лучший вес: {avg_weight} кг\n\n'

        '━━━━━━━━━━━━━━━━━━━━\n'
        '<b>🔥 Стрики</b>\n'
        '━━━━━━━━━━━━━━━━━━━━\n'
        f'├ Игроков со стриком: <b>{streak_players}</b>\n'
        f'├ Средний стрик: <b>{avg_streak} дн.</b>\n'
        f'└ Лучший стрик: <b>{best_streak["value"]} дн.</b> ({best_streak["name"]})\n\n'

        '━━━━━━━━━━━━━━━━━━━━\n'
        '<b>🎁 Бонусы и кейсы</b>\n'
        '━━━━━━━━━━━━━━━━━━━━\n'
        f'├ Кейсов забрано за 24ч: <b>{free_cases_24h}</b>\n'
        f'├ Неудачных кейсов всего: <b>{case_fails}</b>\n'
        f'├ Напоминания включили: <b>{remind_on}</b>\n'
        f'├ Соломенных шляп: <b>{straw_hat}</b>\n'
        f'├ Промокодов использовано: <b>{promo_usages}</b> (топ: {_counter_line(promo_counter, 1)})\n'
        f'└ Популярный титул: {_counter_line(title_counter, 1)}\n\n'

        '━━━━━━━━━━━━━━━━━━━━\n'
        '<b>💎 VIP</b>\n'
        '━━━━━━━━━━━━━━━━━━━━\n'
        f'└ Активных: <b>{vip_count}</b> (ср. остаток: {format.format_short_time(avg_vip)})',
        parse_mode='HTML',
    )
