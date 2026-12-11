import logging
from collections import Counter

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

import config
import db
from logic import format, time as time_logic, vip
from models import User
from utils.funcs import find_users, is_admin
from utils.texts import display_name

logger = logging.getLogger(__name__)
router = Router(name='find')

# Максимальные уровни там, где они известны.
UPGRADE_MAXES = {
    'genetics': 8,
    'selection': 8,
    'agronomy': 4,
    'land': 4,
}

UPGRADE_LABELS = (
    ('🧬 Генетика', 'genetics'),
    ('🌾 Селекция', 'selection'),
    ('⏱ Агрономия', 'agronomy'),
    ('🟫 Земля', 'land'),
    ('📦 Оптовик', 'wholesale'),
    ('💉 Антидот', 'antidote'),
    ('🎓 Агроном-эксперт', 'agronomist_expert'),
    ('💼 Торговый агент', 'trade_agent'),
)


def _crop_name(key: str) -> str:
    """Человекочитаемое имя культуры или сам ключ, если названия нет."""
    crop = config.CROPS.get(key, {})
    name = crop.get('name') if isinstance(crop, dict) else None
    return name or key


def _cd_value(cooldowns, key: str) -> int:
    """Достаёт значение кулдауна и из dict, и из объекта."""
    if cooldowns is None:
        return 0
    if isinstance(cooldowns, dict):
        return cooldowns.get(key) or 0
    return getattr(cooldowns, key, 0) or 0


def _ago(ts: int) -> str:
    """«X назад» или «никогда», если метки ещё не было."""
    return f'{format.format_short_time(ts)} назад' if ts else 'никогда'


def _user_card(user: User) -> str:
    """Максимально подробная карточка игрока для админа."""
    now = time_logic.now()
    reg_days = (now - user.created_at) // 86400 if user.created_at else 0

    if vip.is_vip_active(user):
        vip_text = f'👑 VIP активен — осталось {format.format_short_time(user.vip_until - now)}'
    else:
        vip_text = '❌ VIP не активен'

    busy = sum(1 for s in user.slots if s is not None)
    combos = Counter(
        (s.crop, round(s.weather_growth or 1.0, 2), round(s.weather_sell or 1.0, 2))
        for s in user.slots
        if s is not None
    )
    slots_text = (
        f'├ Посадки: '
        + ', '.join(
            f'{_crop_name(crop)} ×{n} (рост ×{g} / продажа ×{w})'
            for (crop, g, w), n in combos.most_common()
        )
        + f'\n├ Слоты: <b>{busy}/{len(user.slots)}</b>'
    )
    planted_times = [s.planted_at for s in user.slots if s is not None]
    if planted_times:
        slots_text += (
            f'\n├ Свежая посадка: {format.format_short_time(now - max(planted_times))} назад'
            f'\n└ Старейшая: {format.format_short_time(now - min(planted_times))} назад'
        )
    else:
        slots_text += '\n└ Посадок нет'

    ups = user.upgrades
    upgrade_lines = []
    ups_sum = 0
    for label, key in UPGRADE_LABELS:
        val = getattr(ups, key, 0)
        ups_sum += val
        mx = UPGRADE_MAXES.get(key)
        if mx is not None and val >= mx:
            status = 'MAX'
        else:
            cd = _cd_value(user.upgrade_cooldowns, key)
            status = f'⌛ {format.format_short_time(cd - now)}' if cd > now else '✅'
        lvl = f'{val}/{mx}' if mx is not None else str(val)
        upgrade_lines.append(f'├ {label}: {lvl} {status}')

    stats = user.stats
    streak_line = '—' if not user.streak_days else (
        f'{user.streak_days} дн. (рекорд {user.streak_best}, '
        f'клейм: {_ago(now - user.streak_last_claim) if user.streak_last_claim else "никогда"})'
    )

    return (
        '<b>📋 КАРТОЧКА ИГРОКА</b>\n\n'

        '━━━━━━━━━━━━━━━━━━━━\n'
        '<b>👤 Основное</b>\n'
        '━━━━━━━━━━━━━━━━━━━━\n'
        f'├ Ник: <b>{display_name(user)}</b>\n'
        f'├ Username: @{user.username}\n'
        f'├ ID: <code>{user.id}</code>\n'
        f'├ Реф. код: <code>{user.ref_code or "—"}</code>\n'
        f'├ Пришёл по рефералке: {user.referred_by or "нет"}\n'
        f'├ Рефералов: <b>{user.referral_count}</b>\n'
        f'├ На ферме: {reg_days} дн.\n'
        f'└ {vip_text}\n\n'

        '━━━━━━━━━━━━━━━━━━━━\n'
        '<b>💰 Ферма</b>\n'
        '━━━━━━━━━━━━━━━━━━━━\n'
        f'├ Баланс: <b>{format.format_short_number(user.coin)}</b>\n'
        f'{slots_text}\n'
        f'└ Последний сбор: {_ago(now - user.last_collection) if user.last_collection else "никогда"}\n\n'

        '━━━━━━━━━━━━━━━━━━━━\n'
        f'<b>🧪 Прокачка (суммарно {ups_sum})</b>\n'
        '━━━━━━━━━━━━━━━━━━━━\n'
        + '\n'.join(upgrade_lines)
        + '\n\n'

        '━━━━━━━━━━━━━━━━━━━━\n'
        '<b>🏆 Рекорды</b>\n'
        '━━━━━━━━━━━━━━━━━━━━\n'
        f'├ Лучший урожай: <b>{format.format_short_number(stats.best_harvest or 0)}</b>\n'
        f'├ Лучшая культура: {stats.best_crop or "—"}\n'
        f'├ Лучшая мутация: {stats.best_mutation or "—"}\n'
        f'└ Лучший вес: {round(stats.best_weight or 0, 2)} кг\n\n'

        '━━━━━━━━━━━━━━━━━━━━\n'
        '<b>🎁 Бонусы и активность</b>\n'
        '━━━━━━━━━━━━━━━━━━━━\n'
        f'├ Стрик: {streak_line}\n'
        f'├ Бесплатный кейс: {_ago(now - user.last_free_case) if user.last_free_case else "никогда"}\n'
        f'├ Неудачных кейсов: {user.case_fail_count}\n'
        f'├ Напоминания: {"вкл" if user.remind_enabled else "выкл"}'
        + (f' (отправлено: {user.remind_count}, следующее: {_ago(user.remind_next_at - now) if user.remind_next_at else "нет"})' if user.remind_enabled else '')
        + '\n'
        f'└ Промокоды: {", ".join(user.used_promos) if user.used_promos else "—"}\n\n'

        '━━━━━━━━━━━━━━━━━━━━\n'
        '<b>🎖 Профиль</b>\n'
        '━━━━━━━━━━━━━━━━━━━━\n'
        f'├ Соломенная шляпа: {"есть" if user.straw_hat else "нет"}\n'
        f'├ Титулы: {", ".join(user.owned_titles) if user.owned_titles else "—"}\n'
        f'└ Активный титул: {user.active_title or "—"}'
    )


@router.message(Command('find'))
async def find_handler(message: Message) -> None:
    if not is_admin(message.from_user.id):  # type: ignore
        return

    args = (message.text or '').split()[1:]
    if not args:
        await message.reply(
            '❌ Использование: <code>/find &lt;ID | @username | ник&gt;</code>\n'
            'Пример: <code>/find 5685152704</code>',
            parse_mode='HTML',
        )
        return

    query = ' '.join(args)
    users = await db.get_all_users()
    found = find_users(query, users)

    if not found:
        await message.reply(f'❌ Игрок «{query}» не найден.')
        return

    if len(found) > 1:
        lines = [f'⚠️ Найдено {len(found)} игроков, уточните ID:\n']
        for u in found[:10]:
            lines.append(
                f'├ <b>{u.nickname}</b> — <code>{u.id}</code>, '
                f'баланс: {format.format_short_number(u.coin)}'
            )
        if len(found) > 10:
            lines.append(f'└ ... и ещё {len(found) - 10}')
        await message.reply('\n'.join(lines), parse_mode='HTML')
        return

    await message.reply(_user_card(found[0]), parse_mode='HTML')
