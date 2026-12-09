import os
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv
from typing import Literal

load_dotenv()

# ===== ТЕХНИЧЕСКИЕ =====
BOT_TOKEN = os.getenv('BOT_TOKEN')
if not BOT_TOKEN:
    raise RuntimeError('BOT_TOKEN не задан в .env')
DB_PATH = os.getenv('DB_PATH') or 'database.json'
ADMIN_ID: str = os.getenv('ADMIN_ID') or '0'

TIME_UNITS = [
    {'label': 'д', 'sec': 24 * 60 * 60},
    {'label': 'ч', 'sec': 60 * 60},
    {'label': 'м', 'sec': 60},
    {'label': 'с', 'sec': 1},
]

NUMBER_UNITS = [
    {'label': 'трлн', 'value': 1_000_000_000_000},
    {'label': 'млрд', 'value': 1_000_000_000},
    {'label': 'млн',  'value': 1_000_000},
    {'label': 'тыс',  'value': 1_000},
]

HOUR = 60 * 60
DAY = 24 * HOUR

# ===== СТАРТ =====
START_COINS = 100
START_SLOTS = 8

# ===== РАСШИРЕНИЕ =====
SLOT_BASE_PRICE  = 5000
SLOT_PRICE_MULT  = 1.5
SLOT_PRICE_FIRST = 9
SLOT_MAX_COUNT   = 22
SLOT_TOTAL_MAX   = 30

# ===== КУЛЬТУРЫ =====
CROPS = {
    'wheat': {
        'name': 'Пшеница', 'emoji': '🌾',
        'grow_time': 15, 'seed': 15,
        'min_weight_kg': 1.0, 'max_weight_kg': 3.0, 'price_per_kg': 18,
    },
    'cucumber': {
        'name': 'Огурец', 'emoji': '🥒',
        'grow_time': 30, 'seed': 40,
        'min_weight_kg': 1.5, 'max_weight_kg': 3.5, 'price_per_kg': 30,
    },
    'carrot': {
        'name': 'Морковь', 'emoji': '🥕',
        'grow_time': 90, 'seed': 100,
        'min_weight_kg': 2.0, 'max_weight_kg': 5.0, 'price_per_kg': 58,
    },
    'potato': {
        'name': 'Картофель', 'emoji': '🥔',
        'grow_time': 120, 'seed': 200,
        'min_weight_kg': 2.0, 'max_weight_kg': 4.0, 'price_per_kg': 130,
    },
    'strawberry': {
        'name': 'Клубника', 'emoji': '🍓',
        'grow_time': 300, 'seed': 400,
        'min_weight_kg': 0.75, 'max_weight_kg': 2.5, 'price_per_kg': 550,
    },
    'rice': {
        'name': 'Рис', 'emoji': '🍚',
        'grow_time': 450, 'seed': 450,
        'min_weight_kg': 2.0, 'max_weight_kg': 4.0, 'price_per_kg': 420,
    },
    'pepper': {
        'name': 'Перец', 'emoji': '🌶',
        'grow_time': 360, 'seed': 500,
        'min_weight_kg': 0.5, 'max_weight_kg': 1.5, 'price_per_kg': 1100,
    },
    'pumpkin': {
        'name': 'Тыква', 'emoji': '🎃',
        'grow_time': 450, 'seed': 800,
        'min_weight_kg': 5.5, 'max_weight_kg': 15.0, 'price_per_kg': 160,
    },
    'eggplant': {
        'name': 'Баклажан', 'emoji': '🍆',
        'grow_time': 900, 'seed': 1300,
        'min_weight_kg': 2.0, 'max_weight_kg': 4.0, 'price_per_kg': 1000,
    },
    'tomato': {
        'name': 'Помидор', 'emoji': '🍅',
        'grow_time': 900, 'seed': 2000,
        'min_weight_kg': 2.5, 'max_weight_kg': 6.0, 'price_per_kg': 900,
    },
    'corn': {
        'name': 'Кукуруза', 'emoji': '🌽',
        'grow_time': 1200, 'seed': 3000,
        'min_weight_kg': 3.5, 'max_weight_kg': 8.0, 'price_per_kg': 900,
    },
    'broccoli': {
        'name': 'Брокколи', 'emoji': '🥦',
        'grow_time': 1200, 'seed': 4000,
        'min_weight_kg': 3.0, 'max_weight_kg': 5.0, 'price_per_kg': 1600,
    },
    'watermelon': {
        'name': 'Арбуз', 'emoji': '🍉',
        'grow_time': 1800, 'seed': 5000,
        'min_weight_kg': 15.0, 'max_weight_kg': 25.0, 'price_per_kg': 600,
    },
    'peach': {
        'name': 'Персик', 'emoji': '🍑',
        'grow_time': 3600, 'seed': 12000,
        'min_weight_kg': 0.4, 'max_weight_kg': 0.8, 'price_per_kg': 31000,
    },
    'asparagus': {
        'name': 'Спаржа', 'emoji': '🥬',
        'grow_time': 3600, 'seed': 20000,
        'min_weight_kg': 1.0, 'max_weight_kg': 2.0, 'price_per_kg': 18000,
    },
    'grape': {
        'name': 'Виноград', 'emoji': '🍇',
        'grow_time': 7200, 'seed': 30000,
        'min_weight_kg': 8.5, 'max_weight_kg': 15.0, 'price_per_kg': 3700,
    },
    'truffle': {
        'name': 'Трюфель', 'emoji': '🍄',
        'grow_time': 7200, 'seed': 50000,
        'min_weight_kg': 4.0, 'max_weight_kg': 6.0, 'price_per_kg': 14000,
    },
    'pineapple': {
        'name': 'Ананас', 'emoji': '🍍',
        'grow_time': 14400, 'seed': 70000,
        'min_weight_kg': 18.0, 'max_weight_kg': 30.0, 'price_per_kg': 4000,
    },

    # ===== ОСОБЫЕ =====
    'goldenGrape': {
        'name': 'Золотой виноград', 'emoji': '🍇',
        'grow_time': 3600, 'seed': 0, 'from_case': True,
        'min_weight_kg': 80, 'max_weight_kg': 120, 'price_per_kg': 1000,
    },
    'moonWheat': {
        'name': 'Лунная пшеница', 'emoji': '🌌',
        'grow_time': 1800, 'seed': 0, 'from_case': True,
        'min_weight_kg': 80, 'max_weight_kg': 120, 'price_per_kg': 2000,
    },
    'fireFlower': {
        'name': 'Огненный цветок', 'emoji': '🌺',
        'grow_time': 14400, 'seed': 0, 'from_case': True,
        'min_weight_kg': 100, 'max_weight_kg': 150, 'price_per_kg': 5000,
    },
    'crystalFruit': {
        'name': 'Кристальный плод', 'emoji': '🌠',
        'grow_time': 43200, 'seed': 0, 'from_case': True,
        'min_weight_kg': 600, 'max_weight_kg': 900, 'price_per_kg': 4000,
    },
}

CROP_LIST = [
    'crystalFruit', 'fireFlower', 'moonWheat', 'goldenGrape', 'pineapple',
    'truffle', 'grape', 'asparagus', 'peach', 'watermelon', 'broccoli',
    'corn', 'tomato', 'eggplant', 'pumpkin', 'pepper', 'rice', 'strawberry',
    'potato', 'carrot', 'cucumber', 'wheat',
]

CROP_ORDER = [
    'wheat', 'cucumber', 'carrot', 'potato', 'strawberry', 'rice',
    'pepper', 'pumpkin', 'eggplant', 'tomato', 'corn', 'broccoli',
    'watermelon', 'peach', 'asparagus', 'grape', 'truffle', 'pineapple',
]

# ===== МУТАЦИИ =====
MUTATIONS = {
    'cosmic': {'name': 'Космическая', 'emoji': '🌌', 'chance': 0.5,  'mult': 6.0},
    'gold':   {'name': 'Золотая',     'emoji': '🌟', 'chance': 2.9,  'mult': 3.0},
    'cursed': {'name': 'Проклятая',   'emoji': '💀', 'chance': 2.0,  'mult': 0.5},
    'silver': {'name': 'Серебряная',  'emoji': '✨', 'chance': 11.7, 'mult': 1.5},
    'common': {'name': 'Обычная',     'emoji': '',   'chance': 82.9, 'mult': 1.0},
}

MUTATION_ROLL_ORDER: list = ['cosmic', 'cursed', 'gold', 'silver', 'common']
MUTATION_RANK = {'cursed': 0, 'common': 1, 'silver': 2, 'gold': 3, 'cosmic': 4}

# ===== ПОГОДА =====
WEATHER = [
    {'name': 'Ясно',   'emoji': '☀️', 'growth_mult': 1.0, 'sell_mult': 1.0,
        'desc': 'Обычный день на ферме.'},
    {'name': 'Дождь',  'emoji': '🌧',  'growth_mult': 0.8, 'sell_mult': 1.0,
        'desc': 'Рост ускорен на 20%!'},
    {'name': 'Засуха', 'emoji': '🔥',  'growth_mult': 1.2, 'sell_mult': 1.2,
        'desc': 'Рост замедлен, но продажа +20%!'},
]

# ===== VIP =====
VIP_BONUS_MULT = 1.2

# ===== ТИТУЛЫ =====
TITLES = {
    'autumn_magnate': {'name': '🍂 Осенний Магнат', 'emoji': '🍂'},
    'lucky':          {'name': '🎰 Счастливчик',    'emoji': '🎰'},
}

# ===== ЛАБОРАТОРИЯ =====
LAB_UPGRADES = {
    'genetics': {
        'name': 'Генетика', 'emoji': '🧬',
        'desc': 'Повышает шанс золотой мутации',
        'effect_type': 'gold_chance', 'effect_per_level': 0.005,
        'base_price': 30000, 'price_multiplier': 2.5,
        'max_level': 8, 'cooldown_sec': 1800,
    },
    'selection': {
        'name': 'Селекция', 'emoji': '🌾',
        'desc': 'Увеличивает вес урожая',
        'effect_type': 'weight', 'effect_per_level': 0.05,
        'base_price': 20000, 'price_multiplier': 2.5,
        'max_level': 8, 'cooldown_sec': 1800,
    },
    'agronomy': {
        'name': 'Агрономия', 'emoji': '⏱',
        'desc': 'Ускоряет рост культур',
        'effect_type': 'growth_speed', 'effect_per_level': 0.05,
        'base_price': 700000, 'price_multiplier': 2.5,
        'max_level': 4, 'cooldown_sec': 3600,
    },
    'land': {
        'name': 'Земля', 'emoji': '🟫',
        'desc': 'Добавляет грядки',
        'effect_type': 'slots', 'effect_per_level': 1,
        'base_price': 700000, 'price_multiplier': 2.5,
        'max_level': 8, 'cooldown_sec': 3600,
    },
    'wholesale': {
        'name': 'Оптовая закупка', 'emoji': '📦',
        'desc': 'Снижает цену семян',
        'effect_type': 'seed_discount', 'effect_per_level': -0.03,
        'base_price': 200_000, 'price_multiplier': 2.5,
        'max_level': 5, 'cooldown_sec': 3600,
    },
    'antidote': {
        'name': 'Антидот', 'emoji': '💀',
        'desc': 'Снижает шанс Проклятой мутации',
        'effect_type': 'cursed_reduction', 'effect_per_level': -0.0067,
        'base_price': 100_000, 'price_multiplier': 2.5,
        'max_level': 3, 'cooldown_sec': 1800,
    },
    'agronomist_expert': {
        'name': 'Агроном-эксперт', 'emoji': '⚡',
        'desc': 'Ускоряет рост культур (складывается с Агрономией)',
        'effect_type': 'growth_speed', 'effect_per_level': -0.04,
        'base_price': 500_000, 'price_multiplier': 2.5,
        'max_level': 5, 'cooldown_sec': 3600,
    },
    'trade_agent': {
        'name': 'Торговый агент', 'emoji': '💰',
        'desc': 'Повышает цену продажи урожая',
        'effect_type': 'sell_bonus', 'effect_per_level': 0.02,
        'base_price': 400_000, 'price_multiplier': 2.5,
        'max_level': 5, 'cooldown_sec': 3600,
    },
}

# ===== КЕЙСЫ =====
LOOTBOX = {
    'common': {
        'name': 'Обычный кейс',
        'emoji': '📦',
        'price': 10_000,
        'tagline': '💰 до 22 тыс. · EV 113%',
        'drops': [
            {'chance': 40,  'type': 'coins', 'amount': 9_000},
            {'chance': 30,  'type': 'coins', 'amount': 11_200},
            {'chance': 20,  'type': 'coins', 'amount': 13_000},
            {'chance': 8,   'type': 'coins', 'amount': 16_000},
            {'chance': 2,   'type': 'coins', 'amount': 22_000, 'jackpot': True},
        ],
    },
    'silver': {
        'name': 'Серебряный кейс',
        'emoji': '🥈',
        'price': 100_000,
        'tagline': '💰 до 220 тыс. · 💎 VIP 2 дня\n🌱 0.3% — виноград или лунная пшеница · EV 113%',
        'drops': [
            {'chance': 40,  'type': 'coins', 'amount': 90_000}, 
            {'chance': 30,  'type': 'coins', 'amount': 112_000},
            {'chance': 20,  'type': 'coins', 'amount': 130_000},
            {'chance': 8,   'type': 'coins', 'amount': 160_000},
            {'chance': 1.7, 'type': 'coins', 'amount': 220_000}, 
            {'chance': 0.3, 'type': 'seed',  'pool': ['goldenGrape', 'moonWheat'], 'jackpot': True},
        ],
    },
    'gold': {
        'name': 'Золотой кейс',
        'emoji': '🥇',
        'price': 500_000,
        'tagline': '💰 до 1.1 млн · 💎 VIP 3 дня\n🌱 0.4% — огненный цветок · EV 113%',
        'drops': [
            {'chance': 40,  'type': 'coins', 'amount': 460_000},
            {'chance': 30,  'type': 'coins', 'amount': 560_000}, 
            {'chance': 20,  'type': 'coins', 'amount': 650_000}, 
            {'chance': 8,   'type': 'coins', 'amount': 800_000}, 
            {'chance': 1.6, 'type': 'coins', 'amount': 1_100_000},
            {'chance': 0.4, 'type': 'seed',  'pool': ['fireFlower'],'jackpot': True},
        ],
    },
    'platinum': {
        'name': 'Платиновый кейс',
        'emoji': '🪙',
        'price': 1_500_000,
        'tagline': '💰 до 3.3 млн · 💎 VIP 3 дня · EV 113%',
        'drops': [
            {'chance': 40,  'type': 'coins', 'amount': 1_350_000},
            {'chance': 30,  'type': 'coins', 'amount': 1_680_000},
            {'chance': 20,  'type': 'coins', 'amount': 1_950_000},
            {'chance': 8,   'type': 'coins', 'amount': 2_400_000},
            {'chance': 2,   'type': 'coins', 'amount': 3_300_000, 'jackpot': True},
        ],
    },
    'legendary': {
        'name': 'Легендарный кейс',
        'emoji': '💎',
        'price': 3_000_000,
        'tagline': '💰 до 6.5 млн · 💎 VIP 7 дней\n🌱 0.4% — кристальный плод · EV 112%',
        'drops': [
            {'chance': 40,  'type': 'coins', 'amount': 2_700_000},
            {'chance': 30,  'type': 'coins', 'amount': 3_400_000},
            {'chance': 20,  'type': 'coins', 'amount': 3_900_000},
            {'chance': 8,   'type': 'coins', 'amount': 4_800_000},
            {'chance': 1.6, 'type': 'coins', 'amount': 6_500_000},
            {'chance': 0.4, 'type': 'seed',  'pool': ['crystalFruit'], 'jackpot': True},
        ],
    },
    'mythic': {
        'name': 'Мифический кейс',
        'emoji': '🔮',
        'price': 15_000_000,
        'tagline': '💰 до 50 млн · 💎 VIP 10 дней · EV 113%',
        'drops': [
            {'chance': 40,  'type': 'coins', 'amount': 13_500_000},
            {'chance': 30,  'type': 'coins', 'amount': 16_800_000},
            {'chance': 20,  'type': 'coins', 'amount': 19_500_000},
            {'chance': 8,   'type': 'coins', 'amount': 24_000_000},
            {'chance': 1.5, 'type': 'vip',   'days': 10},
            {'chance': 0.5, 'type': 'coins', 'amount': 50_000_000, 'jackpot': True},
        ],
    },
    'daily': {
        'name': 'Ежедневный кейс',
        'emoji': '📅',
        'price': 0,
        'tagline': 'Бесплатно раз в 24 часа\n🌱 0.5% — редкое семя',
        'drops': [
            {'chance': 40,   'type': 'coins', 'amount': 5_000},
            {'chance': 30,   'type': 'coins', 'amount': 8_000},
            {'chance': 20,   'type': 'coins', 'amount': 12_000},
            {'chance': 9.5,  'type': 'coins', 'amount': 15_000},
            {'chance': 0.5,  'type': 'seed',  'pool': ['goldenGrape', 'moonWheat'], 'jackpot': True},
        ],
    },
}

LOOTBOX_ORDER = ['common', 'silver', 'gold', 'platinum', 'legendary', 'mythic']
SEED_FALLBACK_MULT = 0.66

# ===== НАПОМИНАЛКА =====
REMINDER = {
    'CHECK_INTERVAL_SEC': 1800,
    'REPEAT_MIN_MIN': 60,
    'REPEAT_MAX_MIN': 120,
    'QUIET_START': 22,
    'QUIET_END': 9,
    'TZ_OFFSET_HOURS': 3,
    'MAX_PER_BATCH': 3,
}

# ===== СТРИКИ =====
STREAK_TZ_OFFSET_HOURS = 3

# ===== ИВЕНТЫ =====
# Пока нету