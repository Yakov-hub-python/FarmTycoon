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

# ===== СТАРТ =====
START_COINS = 100
START_SLOTS = 8

# ===== РАСШИРЕНИЕ =====
SLOT_BASE_PRICE  = 5000
SLOT_PRICE_MULT  = 2.2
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
    'common': {'name': 'Обычная',   'emoji': '',   'chance': 0.85, 'mult': 1.0},
    'silver': {'name': 'Серебряная', 'emoji': '✨', 'chance': 0.12, 'mult': 1.5},
    'gold':   {'name': 'Золотая',    'emoji': '🌟', 'chance': 0.03, 'mult': 3},
}

MUTATION_ROLL_ORDER: list[Literal['common', 'silver', 'gold']] = ['gold', 'silver', 'common']
MUTATION_RANK = {'common': 0, 'silver': 1, 'gold': 2}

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
}

# ===== КЕЙСЫ =====
LOOTBOX = {
    'common': {
        'name': 'Обычный кейс',
        'emoji': '📦',
        'price': 10_000,
        'tagline': '💰 до 50 тыс.',
        'drops': [
            {'chance': 65,  'type': 'coins', 'amount': 8_800},
            {'chance': 20,  'type': 'coins', 'amount': 10_000},
            {'chance': 10,  'type': 'coins', 'amount': 12_000},
            {'chance': 4,   'type': 'coins', 'amount': 15_000},
            {'chance': 1,   'type': 'coins', 'amount': 50_000, 'jackpot': True},
        ],
    },
    'silver': {
        'name': 'Серебряный кейс',
        'emoji': '🥈',
        'price': 100_000,
        'tagline': '💰 до 150 тыс. · 💎 VIP 2 дня\n🌱 0.3% — виноград или лунная пшеница',
        'drops': [
            {'chance': 60,  'type': 'coins', 'amount': 93_000},
            {'chance': 20,  'type': 'coins', 'amount': 100_000},
            {'chance': 15,  'type': 'coins', 'amount': 120_000},
            {'chance': 3.7, 'type': 'coins', 'amount': 150_000},
            {'chance': 1,   'type': 'vip',   'days': 2},
            {'chance': 0.3, 'type': 'seed',  'pool': ['goldenGrape', 'moonWheat'], 'jackpot': True},
        ],
    },
    'gold': {
        'name': 'Золотой кейс',
        'emoji': '🥇',
        'price': 500_000,
        'tagline': '💰 до 2 млн · 💎 VIP 3 дня\n🌱 0.4% — огненный цветок',
        'drops': [
            {'chance': 60,  'type': 'coins', 'amount': 465_000},
            {'chance': 20,  'type': 'coins', 'amount': 500_000},
            {'chance': 15,  'type': 'coins', 'amount': 600_000},
            {'chance': 3.5, 'type': 'coins', 'amount': 750_000},
            {'chance': 1,   'type': 'vip',   'days': 3},
            {'chance': 0.4, 'type': 'seed',  'pool': ['fireFlower']},
            {'chance': 0.1, 'type': 'coins', 'amount': 2_000_000, 'jackpot': True},
        ],
    },
    'legendary': {
        'name': 'Легендарный кейс',
        'emoji': '💎',
        'price': 3_000_000,
        'tagline': '💰 до 6 млн · 💎 VIP 7 дней\n🌱 0.6% — кристальный плод',
        'drops': [
            {'chance': 60,  'type': 'coins', 'amount': 2_800_000},
            {'chance': 20,  'type': 'coins', 'amount': 3_000_000},
            {'chance': 15,  'type': 'coins', 'amount': 3_600_000},
            {'chance': 3.2, 'type': 'coins', 'amount': 4_500_000},
            {'chance': 1,   'type': 'vip',   'days': 7},
            {'chance': 0.6, 'type': 'seed',  'pool': ['crystalFruit']},
            {'chance': 0.2, 'type': 'coins', 'amount': 6_000_000, 'jackpot': True},
        ],
    },
}

LOOTBOX_ORDER = ['common', 'silver', 'gold', 'legendary']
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