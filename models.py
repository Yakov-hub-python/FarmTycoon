from pydantic import BaseModel, Field
from typing import Dict, List, Optional

# ==========================================
# 1. ВСПОМОГАТЕЛЬНЫЕ МОДЕЛИ (Вложенные объекты)
# ==========================================

class Slot(BaseModel):
    """Модель одной грядки на ферме."""
    crop: str = Field(description="Ключ растения из config.CROPS (например, 'wheat')")
    planted_at: int = Field(description="Unix-время (в секундах) момента посадки")
    weather_growth: float = Field(default=1.0, description="Множитель скорости роста (погода на момент посадки)")
    weather_sell: float = Field(default=1.0, description="Множитель цены продажи (погода на момент посадки)")

class Stats(BaseModel):
    """Личные рекорды игрока."""
    best_harvest: int = Field(default=0, description="Максимальная сумма монет, полученная за один сбор")
    best_crop: Optional[str] = Field(default=None, description="Ключ культуры, с которой был установлен рекорд")
    best_mutation: Optional[str] = Field(default=None, description="Тип мутации при рекорде ('common', 'silver', 'gold')")
    best_weight: float = Field(default=0.0, description="Вес урожая (в кг) при установке рекорда")

class Upgrades(BaseModel):
    """Уровни прокачки лаборатории."""
    genetics: int = Field(default=0, description="Уровень ветки 'Генетика'")
    selection: int = Field(default=0, description="Уровень ветки 'Селекция'")
    agronomy: int = Field(default=0, description="Уровень ветки 'Агрономия'")
    land: int = Field(default=0, description="Уровень ветки 'Земля'")

class UpgradeCooldowns(BaseModel):
    """Время (unix) окончания кулдаунов для покупки следующих уровней лаборатории."""
    genetics: int = Field(default=0, description="Кулдаун Генетики")
    selection: int = Field(default=0, description="Кулдаун Селекции")
    agronomy: int = Field(default=0, description="Кулдаун Агрономии")
    land: int = Field(default=0, description="Кулдаун Земли")


# ==========================================
# 2. ГЛАВНАЯ МОДЕЛЬ ИГРОКА (User)
# ==========================================

class User(BaseModel):
    """
    Главная и единственная модель игрока.
    Все поля строго типизированы. Pydantic автоматически подставит дефолты, если поля нет в JSON.
    """
    # ===== БАЗОВАЯ ИНФОРМАЦИЯ =====
    id: str = Field(description="Telegram ID игрока (храним как строку)")
    ref_code: str = Field(description="Уникальный реферальный код (6 символов)")
    created_at: int = Field(description="Unix-время регистрации в игре (в секундах)")
    
    username: str = Field(default="unknown", description="Telegram @username (без собачки)")
    nickname: str = Field(default="Игрок", description="Отображаемый ник в игре (меняется через /setnick)")
    first_name: Optional[str] = Field(default=None, description="Имя из профиля Telegram")

    # ===== ЭКОНОМИКА =====
    coin: int = Field(default=100, description="Текущий баланс монет")
    leaves: int = Field(default=0, description="Баланс осенних листьев (ивентовая валюта)")

    # ===== ФЕРМА И ИНВЕНТАРЬ =====
    slots: List[Optional[Slot]] = Field(
        default_factory=lambda: [None] * 8, 
        description="Массив грядок. Либо объект Slot, либо None (пусто)"
    )
    seeds: Dict[str, int] = Field(
        default_factory=dict, 
        description="Инвентарь семян. Ключ - растение, значение - количество"
    )

    # ===== ПРОГРЕСС И СТАТИСТИКА =====
    stats: Stats = Field(default_factory=Stats, description="Рекорды игрока")
    upgrades: Upgrades = Field(default_factory=Upgrades, description="Уровни прокачки лаборатории")
    upgrade_cooldowns: UpgradeCooldowns = Field(default_factory=UpgradeCooldowns, description="Кулдауны лаборатории")

    # ===== МЕХАНИКИ УДЕРЖАНИЯ (Напоминания) =====
    remind_enabled: bool = Field(default=True, description="Включены ли Push-уведомления от бота")
    remind_next_at: int = Field(default=0, description="Unix-время, когда можно отправить следующее напоминание")
    remind_count: int = Field(default=0, description="Сколько напоминаний отправлено за текущую сессию")

    # ===== МЕХАНИКИ УДЕРЖАНИЯ (Стрики / Дейлики) =====
    streak_days: int = Field(default=0, description="Текущая серия ежедневных входов")
    streak_best: int = Field(default=0, description="Рекордная серия ежедневных входов")
    streak_last_claim: int = Field(default=0, description="Unix-время последнего получения бонуса (для стриков)")
    last_collection: int = Field(default=0, description="Unix-время последнего получения награды (легаси-поле)")

    # ===== СОЦИАЛКА И VIP =====
    referred_by: Optional[str] = Field(default=None, description="ID игрока, который пригласил (реферера)")
    referral_count: int = Field(default=0, description="Сколько друзей пригласил сам игрок")
    vip_until: int = Field(default=0, description="Unix-время окончания VIP-статуса")

    # ===== ПРОМО И КОСМЕТИКА =====
    used_promos: List[str] = Field(default_factory=list, description="Список уже активированных промокодов")
    straw_hat: bool = Field(default=False, description="Куплена ли соломенная шляпа (ускоряет рост)")
    owned_titles: List[str] = Field(default_factory=list, description="Список ID купленных/полученных титулов")
    active_title: Optional[str] = Field(default=None, description="ID текущего надетого титула")