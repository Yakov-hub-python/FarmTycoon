from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CopyTextButton
from urllib.parse import quote
from config import CROPS, CROP_ORDER, TITLES, LOOTBOX, LOOTBOX_ORDER, SLOT_MAX_COUNT, LAB_UPGRADES, DAY
import logic.time as time_logic
import logic.format as fmt
import logic.expand as expand_logic
import logic.upgrades as upg_logic
import logic.lootbox as lootbox_logic
from models import User, Slot

def _slot_label(i: int, slot: Slot | None, user: User) -> str:
    if slot is None:
        return f"🌱{i + 1}"
    
    crop = CROPS.get(slot.crop)
    if not crop:
        return f"🌱{i + 1}"
    
    left = time_logic.time_left(slot, user)
    if left > 0:
        return f"{crop['emoji']}{fmt.format_short_time(left, max_units=1)}"
    return f"✅{crop['emoji']}"

def start_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='🌾 Моя ферма', callback_data='farm')]
    ])

def main_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='🌾 Моя ферма', callback_data='farm')],
        [InlineKeyboardButton(text='🛒 Магазин', callback_data='shop')],
        [InlineKeyboardButton(text='🧪 Лаборатория', callback_data='lab')],
        [
            InlineKeyboardButton(text='🎁 Кейсы', callback_data='lootbox'),
            InlineKeyboardButton(text='🏆 Топы', callback_data='top'),
            InlineKeyboardButton(text='ℹ️ Помощь', callback_data='help')
        ],
        [InlineKeyboardButton(text='📅 Бонус', callback_data='daily')],
        [
            InlineKeyboardButton(text='👤 Профиль', callback_data='profile'),
            InlineKeyboardButton(text='🤝 Друзья', callback_data='friends')
        ],
    ])

def back_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='⬅️ В меню', callback_data='menu')]
    ])

def after_harvest_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='🌾 К ферме', callback_data='farm')],
        [InlineKeyboardButton(text='⬅️ В меню', callback_data='menu')]
    ])

def farm_kb(user: User) -> InlineKeyboardMarkup:
    rows = []
        
    slot_btns = [
        InlineKeyboardButton(text=_slot_label(i, slot, user), callback_data=f"slot:{i}")
        for i, slot in enumerate(user.slots)
    ]
    for i in range(0, len(slot_btns), 3):
        rows.append(slot_btns[i:i+3])
        
    lab_slots = user.upgrades.land
    money_slots = len(user.slots) - lab_slots

    if any(time_logic.is_ready(slot, user) for slot in user.slots):
        rows.append([InlineKeyboardButton(text='🧺 Собрать всё', callback_data='harvest_all')])
    
    if money_slots < SLOT_MAX_COUNT:
        price = expand_logic.next_slot_price(user)
        rows.append([
            InlineKeyboardButton(
                text=f"🟫 Расширить ({fmt.format_short_number(price, 3)})", 
                callback_data='expand'
            )
        ])
    else:
        rows.append([
            InlineKeyboardButton(
                text="🟫 Расширение — MAX ✅", 
                callback_data='expand_max'
            )
        ])
        
    rows.append([InlineKeyboardButton(text='🔄 Обновить', callback_data='farm')])
    rows.append([
        InlineKeyboardButton(text='🛒 Магазин', callback_data='shop'),
        InlineKeyboardButton(text='⬅️ В меню', callback_data='menu')
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=rows)

def shop_kb(user: User, count: int = 1) -> InlineKeyboardMarkup:
    rows = []
    
    # Кнопки количества
    options = [1, 2, 3, 4, 5, 8, 10, 16, 20, 23, 25, 30]
    count_btns = [
        InlineKeyboardButton(
            text=f"✅ X{opt}" if opt == count else f"X{opt}", 
            callback_data=f"update_count_{opt}"
        ) for opt in options
    ]
    for i in range(0, len(count_btns), 4):
        rows.append(count_btns[i:i+4])
        
    # Семена (по 3 в ряд)
    seed_btns = [
        InlineKeyboardButton(
            text=f"{CROPS[key]['emoji']} {fmt.format_short_number(upg_logic.get_seed_price(user, key) * count)}",
            callback_data=f"plant:{key}:{count}"
        ) for key in CROP_ORDER
    ]
    for i in range(0, len(seed_btns), 3):
        rows.append(seed_btns[i:i+3])
        
    # Навигация
    rows.append([
        InlineKeyboardButton(text='⬅️ На ферму', callback_data='farm'),
        InlineKeyboardButton(text='⬅️ В меню', callback_data='menu')
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=rows)

def tops_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='💰 По монетам', callback_data='top_coins')],
        [InlineKeyboardButton(text='🏆 Лучший урожай', callback_data='top_harvest')],
        [InlineKeyboardButton(text='⬅️ В меню', callback_data='menu')]
    ])

def friends_kb(user: User) -> InlineKeyboardMarkup:
    link = f"https://t.me/FarmTycoonGameBot?start=ref_{user.ref_code}"
    
    share_text = quote('Залетай на мою ферму! Получишь 1500 монет на старт 🚜')
    
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='📤 Поделиться', url=f"https://t.me/share/url?url={link}&text={share_text}")],
        [InlineKeyboardButton(text='📋 Скопировать', copy_text=CopyTextButton(text=link))],
        [InlineKeyboardButton(text='⬅️ В меню', callback_data='menu')]
    ])

def titles_kb(user: User) -> InlineKeyboardMarkup:
    rows = []
    if user.owned_titles:
        title_btns = []
        for title_id in user.owned_titles:
            title = TITLES.get(title_id)
            if not title: continue
            text = f"✅ {title['name']}" if user.active_title == title_id else title['name']
            title_btns.append(InlineKeyboardButton(text=text, callback_data=f"equip_title:{title_id}"))
            
        for i in range(0, len(title_btns), 2):
            rows.append(title_btns[i:i+2])
            
        if user.active_title:
            rows.append([InlineKeyboardButton(text='❌ Снять титул', callback_data='equip_title:none')])
            
    rows.append([InlineKeyboardButton(text='⬅️ Назад в профиль', callback_data='profile')])
    return InlineKeyboardMarkup(inline_keyboard=rows)

def profile_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='🎨 Мои титулы', callback_data='titles_menu')],
        [InlineKeyboardButton(text='⬅️ В меню', callback_data='menu')]
    ])

def _upgrade_button(user: User, key: str) -> tuple[str, str]:
    cfg = LAB_UPGRADES[key]
    level = getattr(user.upgrades, key, 0)
    price = upg_logic.get_upgrade_price(user, key)
    cd = upg_logic.get_upgrade_cooldown_left(user, key)
    
    if level >= cfg['max_level']:
        return f"{cfg['emoji']} {cfg['name']} · MAX", 'lab:noop'
    if cd > 0:
        return f"{cfg['emoji']} · ⏱ {fmt.format_short_time(cd)}", f"lab_cd_{key}"
    if price is not None and user.coin < price:
        return f"{cfg['emoji']} · 💰 {fmt.format_short_number(price, 3)}", f"lab_poor_{key}"
        
    return f"{cfg['emoji']} · {fmt.format_short_number(price, 3)}", f"lab_buy_{key}" #type: ignore

def lab_main_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text='🌱 Ферма', callback_data='lab_tab:farm'),
            InlineKeyboardButton(text='🏪 Бизнес', callback_data='lab_tab:business')
        ],
        [InlineKeyboardButton(text='⬅️ В меню', callback_data='menu')]
    ])

def lab_kb(user: User, tab: str = 'farm') -> InlineKeyboardMarkup:
    rows = []
    
    if tab == 'farm':
        order = ['genetics', 'selection', 'agronomy', 'land']
        tabs_row = [
            InlineKeyboardButton(text='🌱 Ферма ✅', callback_data='lab:noop'),
            InlineKeyboardButton(text='🏪 Бизнес', callback_data='lab_tab:business')
        ]
    else:
        order = ['wholesale', 'antidote', 'agronomist_expert', 'trade_agent']
        tabs_row = [
            InlineKeyboardButton(text='🌱 Ферма', callback_data='lab_tab:farm'),
            InlineKeyboardButton(text='🏪 Бизнес ✅', callback_data='lab:noop')
        ]
        
    rows.append(tabs_row)
    
    row1 = []
    for k in order[0:2]:
        text, cb = _upgrade_button(user, k)
        row1.append(InlineKeyboardButton(text=text, callback_data=cb))
        
    row2 = []
    for k in order[2:4]:
        text, cb = _upgrade_button(user, k)
        row2.append(InlineKeyboardButton(text=text, callback_data=cb))
        
    rows.append(row1)
    rows.append(row2)
    
    rows.append([
        InlineKeyboardButton(text='🔄 Обновить', callback_data=f'lab_tab:{tab}'),
        InlineKeyboardButton(text='⬅️ В меню', callback_data='menu')
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=rows)

def lootbox_kb(user: User) -> InlineKeyboardMarkup:
    rows = []
    buttons = []

    for key in LOOTBOX_ORDER:
        box = lootbox_logic.get_lootbox(key)
        if not box:
            continue
        buttons.append(
            InlineKeyboardButton(
                text=f"{box['emoji']} {fmt.format_short_number(box['price'])}",
                callback_data=f"lootbox_open:{key}"
            )
        )

    for i in range(0, len(buttons), 2):
        rows.append(buttons[i:i+2])

    daily_box = LOOTBOX.get('daily')
    if daily_box:
        now_sec = time_logic.now()
        remaining = user.last_free_case + DAY - now_sec
        if remaining <= 0:
            rows.append([
                InlineKeyboardButton(
                    text=daily_box['emoji'] + ' Ежедневный кейс',
                    callback_data='lootbox_open:daily'
                )
            ])
        else:
            rows.append([
                InlineKeyboardButton(
                    text=f'🎁 Следующий кейс через {fmt.format_short_time(remaining, max_units=1)}',
                    callback_data='lootbox:daily_claimed_noop'
                )
            ])

    rows.append([InlineKeyboardButton(text='⬅️ В меню', callback_data='menu')])
    return InlineKeyboardMarkup(inline_keyboard=rows)

def remind_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='🧺 Собрать урожай', callback_data='farm')],
        [InlineKeyboardButton(text='🔕 Не напоминать', callback_data='remind_off')]
    ])

def remind_menu_kb(user: User) -> InlineKeyboardMarkup:
    if user.remind_enabled:
        return InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='🔕 Выключить', callback_data='remind_off')],
            [InlineKeyboardButton(text='⬅️ В меню', callback_data='menu')]
        ])
    else:
        return InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='🔔 Включить', callback_data='remind_on')],
            [InlineKeyboardButton(text='⬅️ В меню', callback_data='menu')]
        ])

def daily_kb(state: dict) -> InlineKeyboardMarkup:
    rows = []
    if state.get('can_claim'):
        rows.append([InlineKeyboardButton(text='📅 Забрать награду', callback_data='daily_claim')])
    rows.append([InlineKeyboardButton(text='⬅️ В меню', callback_data='menu')])
    return InlineKeyboardMarkup(inline_keyboard=rows)