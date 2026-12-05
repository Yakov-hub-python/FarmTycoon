from config import CROPS, CROP_ORDER, MUTATIONS, MUTATION_RANK, TITLES, LAB_UPGRADES, LOOTBOX, LOOTBOX_ORDER, STREAK_REWARDS
import logic.vip as vip_logic
import logic.time as time_logic
import logic.weather as weather_logic
import logic.upgrades as upg_logic
import logic.format as fmt
from models import User

def escape_html(s: str | None) -> str:
    if s is None: return ''
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def display_name(user: User) -> str:
    prefix = ''
    if user.active_title and user.active_title in TITLES:
        prefix += TITLES[user.active_title]['emoji'] + ' '
    if vip_logic.is_vip_active(user):
        prefix += '💎 '

    if user.nickname and user.nickname != 'Игрок':
        return escape_html(prefix + user.nickname)
    if user.username and user.username != 'unknown':
        return escape_html(prefix + user.username)
    return prefix + 'Игрок'

WELCOME = (
    "🌾 <b>FARM TYCOON</b>\n\n"
    "Добро пожаловать на твою ферму!\n"
    "Сажай семена, собирай урожай, лови золотые мутации и богатей.\n\n"
    "👇 Жми кнопку ниже, чтобы начать:"
)

HELP = (
    "ℹ️ <b>СПРАВКА ПО ИГРЕ</b>\n\n"
    "Твоя цель — растить культуры, собирать урожай и богатеть. Вот всё, что нужно знать для старта.\n\n"
    "<b>🌱 Основы</b>\n"
    "1. Зайди в <b>🌾 Моя ферма</b> и посади семена.\n"
    "2. Подожди, пока таймер закончится.\n"
    "3. Нажми «Собрать» и получи монеты.\n"
    "Трать монеты на новые семена и расширение фермы!\n\n"
    "<b>🌦 Погода</b>\n"
    "Меняется каждые 2 часа. <b>Дождь</b> ускоряет рост, <b>Засуха</b> повышает цену продажи, <b>Ясно</b> — нейтрально. Погода фиксируется в момент посадки!\n\n"
    "<b>🧬 Мутации</b>\n"
    "Каждый сбор может дать мутацию:\n"
    "✨ Серебряная — ×1.5 к цене\n"
    "🌟 Золотая — ×3 к цене (выпадает редко!)\n\n"
    "<b>🧪 Лаборатория</b>\n"
    'Главный способ усилить ферму. Открывай в меню<b>"🧪 Лаборатория"</b> и прокачивай ветки:\n'
    "🧬 Генетика — шанс золотой мутации\n"
    "🌾 Селекция — вес урожая\n"
    "⏱ Агрономия — скорость роста\n"
    "🟫 Земля — доп. грядки (всего до 20 слотов)\n"
    "<i>У веток есть кулдаун между покупками.</i>\n\n"
    "<b>💎 VIP и Друзья</b>\n"
    "• VIP даёт <b>+20%</b> к прибыли за каждый сбор.\n"
    "• За друга вы получаете 5.000 монет, когда он соберёт 5 урожаев. Друг — 1.500 на старт.\n"
    "Ссылка в меню «🤝 Друзья».\n\n"
    "<b>🕹 Команды</b>\n"
    "/start — перезапуск бота\n"
    "/menu — главное меню\n"
    "/me — профиль и рекорды\n"
    "/promo — активировать код (ищи в @dedayson_news)\n"
    "/help — эта справка"
)

PLANT_ERRORS = {
    'unknown_crop': '❓ Такой культуры нет. Выбери из списка!',
    'no_free_slots': '🌱 Все грядки заняты. Собери урожай или расширь поле!',
    'not_enough_coins': '💰 Монет не хватает. Собери урожай или подожди немного!',
    'no_seeds': '🎒 Нет семян. Купи на рынке — /farm → 🌱 Культуры',
    'slot_occupied': '🌱 Тут уже что-то растёт. Собери урожай сначала',
    'bad_slot': '❌ Неверный слот. Попробуй ещё раз',
}

def menu_text(user: User) -> str:
    left_time_vip = user.vip_until - time_logic.now() if vip_logic.is_vip_active(user) else 0
    
    vip_status = f"👑 <b>VIP активен еще {fmt.format_time(left_time_vip)}</b>\n" if vip_logic.is_vip_active(user) else "❌ <b>VIP не активен</b>\n"
    
    return (
        f"🌾 <b>FARM TYCOON</b>\n\n"
        f"👤 Ник: <b>{display_name(user)}</b>\n"
        f"💰 Баланс: <b>{fmt.format_number(user.coin)}</b> монет\n"
        f"💎 VIP: {vip_status}"
        f"🌱 Слотов: {len(user.slots)}\n\n"
        f"👇 Выбери действие:"
    )

def farm_text(user: User) -> str:
    total = len(user.slots)
    busy = sum(1 for slot in user.slots if slot is not None)
    ready = sum(1 for slot in user.slots if time_logic.is_ready(slot, user))
    
    status = f"🌱 Занято: {busy}/{total}"
    if ready > 0: status += f" · ✅ Готово: {ready}"
    
    weather = weather_logic.get_current_event()

    return (
        f"🚜 <b>ТВОЯ ФЕРМА</b>\n\n"
        f"💰 Баланс: <b>{fmt.format_number(user.coin)}</b> монет\n"
        f"{weather['emoji']} {weather['name']}\n{weather['desc']}\n\n"
        f"{status}\n\n"
        f"👇 Выбери слот или купи семена:"
    )

def shop_text(user: User) -> str:
    return (
        f"🛒 <b>МАГАЗИН СЕМЯН</b>\n\n"
        f"💰 Баланс: <b>{fmt.format_number(user.coin)}</b> монет\n\n"
        f"Выбери количество (сверху) и нажми на семя:"
    )

def harvest_text(items: list[dict], balance: int) -> str:
    groups = {}
    for item in items:
        key = f"{item['crop']}:{item['mutation']}"
        if key not in groups:
            groups[key] = {'crop': item['crop'], 'mutation': item['mutation'], 'count': 0, 'sum': 0, 'weight': 0.0}
        groups[key]['count'] += 1
        groups[key]['sum'] += float(item.get('reward', 0))
        groups[key]['weight'] += float(item.get('weight', 0))

    # Сортировка
    def sort_key(g):
        rank = MUTATION_RANK.get(g['mutation'], 0)
        idx = CROP_ORDER.index(g['crop']) if g['crop'] in CROP_ORDER else 99
        return (rank, idx)

    sorted_groups = sorted(groups.values(), key=sort_key)
    
    lines = []
    for g in sorted_groups:
        crop = CROPS.get(g['crop'])
        mut = MUTATIONS.get(g['mutation'])
        if not crop or not mut: continue
        
        weight_str = f"{g['weight']:.1f}"
        
        if g['mutation'] == 'common':
            lines.append(f"{crop['emoji']} {crop['name']} ×{g['count']} ({weight_str} кг)")
        else:
            lines.append(f"{mut['emoji']} {mut['name']} {crop['emoji']} ×{g['count']} ({weight_str} кг) (+{fmt.format_number(int(g['sum']))})")

    total_reward = sum(int(item.get('reward', 0)) for item in items)
    
    parts = ["✅ <b>СОБРАНО!</b>"]
    if lines:
        parts.append("")
        parts.extend(lines)
    
    parts.append("")
    parts.append(f"💰 Получено: <b>{fmt.format_number(total_reward)}</b> монет")
    parts.append(f"💼 Баланс: <b>{fmt.format_number(balance)}</b>")
    
    return "\n".join(parts)

def top_coins_text(users: list[User]) -> str:
    if not users: return "💰 <b>ТОП БОГАЧЕЙ</b>\n\nПока пусто."
    lines = [f"{i + 1}. <b>{display_name(u)}</b> — {fmt.format_short_number(u.coin)} монет" for i, u in enumerate(users)]
    return f"💰 <b>ТОП БОГАЧЕЙ</b>\n(Текущий баланс)\n\n" + "\n".join(lines)

def top_harvest_text(users: list[User]) -> str:
    if not users: return "🏆 <b>ТОП УРОЖАЕВ</b>\n\nПока никто не собрал урожай."
    
    lines = []
    for i, u in enumerate(users):
        name = display_name(u)
        crop = CROPS.get(u.stats.get('best_crop')) #type: ignore
        mutation = MUTATIONS.get(u.stats.get('best_mutation')) #type: ignore
        
        best_harvest = u.stats.get('best_harvest', 0)
        
        if not crop or not mutation:
            lines.append(f"{i + 1}. <b>{name}</b> — {fmt.format_short_number(best_harvest)}") #type: ignore
            continue
            
        mut_text = f"{mutation['emoji']} " if mutation['emoji'] else ""
        crop_text = f"{mut_text}{crop['emoji']}"
        weight = float(u.stats.get('best_weight', 0)) #type: ignore
        weight_text = f" {weight:.1f} кг" if weight > 0 else ""
        
        lines.append(f"{i + 1}. <b>{name}</b> — {fmt.format_short_number(best_harvest)} ({crop_text}{weight_text})") #type: ignore
        
    return f"🏆 <b>ТОП УРОЖАЕВ</b>\n(Лучший сбор за раз)\n\n" + "\n".join(lines)

def friends_text(user: User) -> str:
    link = f"https://t.me/FarmTycoonGameBot?start=ref_{user.ref_code}"
    count = user.referral_count or 0
    
    count_line = (
        "👥 Вы пока никого не пригласили.\n🔗 Поделитесь ссылкой ниже — и получите бонус!" 
        if count == 0 else 
        f"👥 Вы пригласили: <b>{count}</b> чел. <i>Отличная работа!</i>"
    )
    
    return (
        f"🤝 <b>ДРУЗЬЯ</b>\n\n"
        f"Приглашайте друзей — и получайте бонусы!\n"
        f"Вы получите <b>5.000</b> монет, когда друг соберёт <b>5 урожаев</b>.\n"
        f"Друг получит <b>1.500</b> монет на старт сразу.\n\n"
        f"{count_line}\n\n"
        f"🔗 Ваша ссылка:\n<code>{link}</code>\n\n"
        f"Отправьте её другу или нажмите «Поделиться»!"
    )

def titles_text(user: User) -> str:
    text = "🎨 <b>ВАШИ ТИТУЛЫ</b>\n\n"
    
    if not user.owned_titles:
        return text + (
            "👑 У вас пока нет титулов.\n\n"
        )
        
    active_entry = TITLES.get(user.active_title) if user.active_title else None
    active_name = active_entry['name'] if active_entry else None
    
    if user.active_title and not active_entry:
        user.active_title = None
        
    text += f"👑 Текущий титул: <b>{active_name}</b>\n\n" if active_name else "👑 Текущий титул: <i>не выбран</i>\n\n"
    text += "👇 Нажмите на титул ниже, чтобы надеть его:"
    return text

def me_text(user: User) -> str:
    is_vip = vip_logic.is_vip_active(user)
    left_time_vip = user.vip_until - time_logic.now() if is_vip else 0
    
    best_harvest_str = 'Пока нет рекордов'
    if user.stats and user.stats.get('best_harvest', 0) > 0: #type: ignore
        crop = CROPS.get(user.stats.get('best_crop')) #type: ignore
        mut = MUTATIONS.get(user.stats.get('best_mutation')) #type: ignore
        weight = f"{user.stats.get('best_weight', 0):.1f} кг" if user.stats.get('best_weight') else ''
        
        if crop and mut:
            mut_text = f"{mut['emoji']} " if mut['emoji'] else ""
            best_harvest_str = f"{fmt.format_short_number(user.stats['best_harvest'])} ({mut_text}{crop['emoji']} {weight})" #type: ignore
        else:
            best_harvest_str = f"{fmt.format_short_number(user.stats['best_harvest'])} монет" #type: ignore

    left_day_to_reg = (time_logic.now() - user.created_at) // 86400 if user.created_at else 0
    status_text = f"👑 <b>VIP активен еще <i>{fmt.format_time(left_time_vip)}</i></b>" if is_vip else '❌ <b>VIP не активен</b>'

    return (
        f"👤 <b>ПРОФИЛЬ ИГРОКА</b>\n\n"
        f"🏷 Ник: <b>{display_name(user)}</b>\n"
        f"🆔 ID: <code>{user.id}</code>\n"
        f"Статус: {status_text}\n\n"
        f"💰 Баланс: <b>{fmt.format_short_number(user.coin)}</b> монет\n"
        f"🚜 На ферме с <b>{fmt.format_date(user.created_at)}(<i>{left_day_to_reg} дн.</i>)</b>\n"
        f"🏆 Рекорд урожая: {best_harvest_str}"
    )

def _upgrade_effect_text(cfg: dict, level: int) -> str:
    value = level * cfg['effect_per_level']
    e_type = cfg['effect_type']
    if e_type == 'goldChance': return f"+{value * 100:.1f}% к золотой мутации"
    if e_type == 'weight': return f"+{value * 100:.0f}% к весу урожая"
    if e_type == 'growthSpeed': return f"−{value * 100:.0f}% ко времени роста"
    if e_type == 'slots': return f"+{value} {'слот' if value == 1 else 'слотов'}"
    return ''

def _upgrade_status_line(user: User, key: str, price: int | None, cooldown_left: int) -> str:
    cfg = LAB_UPGRADES[key]
    level = user.upgrades.get(key, 0)
    
    if level >= cfg['max_level']: return '   ✅ <b>MAX</b>'
    if cooldown_left > 0: return f"   ⏱ Доступно через {fmt.format_time(cooldown_left)}"
    if price is not None and user.coin < price: return f"   💰 Нужно {fmt.format_short_number(price)} (не хватает)"
    return f"   💰 Следующий: <b>{fmt.format_short_number(price)}</b> монет · ✅ Доступно" #type: ignore

def upgrade_text(user: User) -> str:
    text = "🧪 <b>ЛАБОРАТОРИЯ АГРОНОМА</b>\n\nПрокачивай ветки — усиливай ферму. У каждой ветки свой кулдаун.\n\n"
    
    for key in ['genetics', 'selection', 'agronomy', 'land']:
        cfg = LAB_UPGRADES[key]
        level = user.upgrades.get(key, 0)
        price = upg_logic.get_upgrade_price(user, key)
        cd_left = upg_logic.get_upgrade_cooldown_left(user, key)
        effect = _upgrade_effect_text(cfg, level)
        
        text += f"{cfg['emoji']} <b>{cfg['name']}</b> — ур. {level}/{cfg['max_level']}\n"
        text += f"   {cfg['desc']}\n"
        if effect: text += f"   {effect}\n"
        text += _upgrade_status_line(user, key, price, cd_left) + "\n\n"
        
    text += f"💰 Твой баланс: <b>{fmt.format_number(user.coin)}</b> монет\n"
    return text

def lootbox_text(user: User) -> str:
    text = "📦 <b>Кейсы</b>\n\n"
    for key in LOOTBOX_ORDER:
        box = LOOTBOX.get(key)
        if not box: continue
        text += f"{box['emoji']} <b>{box['name']}</b> — {fmt.format_short_number(box['price'])}\n"
        if box.get('tagline'):
            text += f"{box['tagline']}\n"
        text += "\n"
        
    text += "🌱 Семя сажается сразу. Если грядок нет —\n"
    text += "🌱 Если грядок нет — компенсация 66% монетами.\n\n"
    text += f"💰 Твой баланс: <b>{fmt.format_short_number(user.coin)}</b>"
    return text

def remind_text(ready_slots: list) -> str:
    return (
        f"🌾 <b>Урожай на твоей ферме созрел!</b>\n\n"
        f"Ждут сбора: <b>{len(ready_slots)}</b> грядок.\n\n"
        f"<blockquote>🚜 <i>Не дай урожаю пропасть — забери его прямо сейчас!</i></blockquote>\n\n"
    )

def remind_off_text() -> str:
    return "🔕 <b>Напоминания отключены</b>\n\nВернуть: /remind on"

def remind_status_text(user: User) -> str:
    if user.remind_enabled:
        return "🔔 Напоминания: включены\n\nВыключить: /remind off"
    return "🔕 Напоминания: выключены\n\nВключить: /remind on"

def daily_text(user: User, state: dict) -> str:
    rewards = STREAK_REWARDS
    claimed = state['day'] - 1 if state['can_claim'] else state['day']
    
    cells = []
    for i in range(1, len(rewards) + 1):
        amount = fmt.format_short_number(rewards[i - 1])
        if i <= claimed:
            cells.append(f"✅{amount}")
        elif i == state['day'] and state['can_claim']:
            cells.append(f"🎁{amount}")
        else:
            cells.append(f"🔒{amount}")
            
    lines = [
        "📅 <b>Ежедневный бонус</b>",
        f"🔥 Серия: <b>{user.streak_days} дн.</b> <i>(рекорд: {user.streak_best})</i>",
        ""
    ]
    
    if not state['continues'] and user.streak_days > 0:
        lines.extend(["⚠️ <i>Серия прервалась! Начинаем заново.</i>", ""])
        
    lines.append(f"<blockquote>{' ─ '.join(cells)}</blockquote>")
    lines.append("")
    
    if state['can_claim']:
        lines.append(f"🎁 <b>Награда дня {state['day']} уже ждёт тебя!</b>")
    else:
        next_day = min(state['day'] + 1, len(rewards))
        max_note = ' (максимальная)' if state['day'] >= len(rewards) else ''
        lines.append(f"✅ <i>Возвращайся завтра за наградой {next_day} дня{max_note}.</i>")
        
    return "\n".join(lines)