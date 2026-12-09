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
    genetics: int = Field(default=0)
    selection: int = Field(default=0)
    agronomy: int = Field(default=0)
    land: int = Field(default=0)
    wholesale: int = Field(default=0)
    antidote: int = Field(default=0)
    agronomist_expert: int = Field(default=0)
    trade_agent: int = Field(default=0)  

class UpgradeCooldowns(BaseModel):
    """Unix-время окончания кулдаунов для покупки следующих уровней лаборатории."""
    genetics: int = Field(default=0)
    selection: int = Field(default=0)
    agronomy: int = Field(default=0)
    land: int = Field(default=0)
    wholesale: int = Field(default=0)
    antidote: int = Field(default=0)
    agronomist_expert: int = Field(default=0)
    trade_agent: int = Field(default=0)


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

    username: str = Field(default="unknown")
    nickname: str = Field(default="Игрок")

    # ===== ЭКОНОМИКА =====
    coin: int = Field(default=100)

    # ===== ФЕРМА И ИНВЕНТАРЬ =====
    slots: List[Optional[Slot]] = Field(default_factory=lambda: [None] * 8)

    # ===== ПРОГРЕСС И СТАТИСТИКА =====
    stats: Stats = Field(default_factory=Stats)
    upgrades: Upgrades = Field(default_factory=Upgrades)
    upgrade_cooldowns: UpgradeCooldowns = Field(default_factory=UpgradeCooldowns)

    # ===== МЕХАНИКИ УДЕРЖАНИЯ (Напоминания) =====
    remind_enabled: bool = Field(default=True)
    remind_next_at: int = Field(default=0)
    remind_count: int = Field(default=0)

    # ===== МЕХАНИКИ УДЕРЖАНИЯ (Стрики / Дейлики) =====
    streak_days: int = Field(default=0)
    streak_best: int = Field(default=0)
    streak_last_claim: int = Field(default=0)
    last_collection: int = Field(default=0)
    
    # ===== КЕЙСЫ =====
    last_free_case: int = 0
    case_fail_count: int = 0

    # ===== СОЦИАЛКА И VIP =====
    referred_by: Optional[str] = Field(default=None)
    referral_count: int = Field(default=0)
    vip_until: int = Field(default=0)

    # ===== ПРОМО И КОСМЕТИКА =====
    used_promos: List[str] = Field(default_factory=list)
    straw_hat: bool = Field(default=False)
    owned_titles: List[str] = Field(default_factory=list)
    active_title: Optional[str] = Field(default=None)