import json
import asyncio
import random
import string
import logging
from pathlib import Path
from typing import Any

# Импортируем модель и конфиг
from models import User
from config import DB_PATH, START_COINS, START_SLOTS, CROPS, SLOT_TOTAL_MAX
from logic.time import now

logger = logging.getLogger(__name__)

# ===== ОЧЕРЕДЬ ЗАПИСИ (Мьютекс) =====
# В Python вместо цепочки Promise используется asyncio.Lock
_lock = asyncio.Lock()

def _generate_ref_code() -> str:
    """Генерирует случайный 6-значный реф-код (буквы + цифры)."""
    chars = string.ascii_uppercase + string.digits
    return ''.join(random.choices(chars, k=6))

def _new_user(user_id: str) -> User:
    """Создает нового игрока с дефолтными значениями."""
    return User(
        id=str(user_id),
        ref_code=_generate_ref_code(),
        created_at=now(),
        coin=START_COINS,
        slots=[None] * START_SLOTS,
    )

async def _read_db() -> dict[str, Any]:
    """
    Читает базу. Нет файла — пустая. Битый — в .corrupt, пустая.
    """
    path = Path(DB_PATH)
    
    if not path.exists():
        return {"users": {}}
        
    try:
        # Асинхронное чтение файла
        raw = await asyncio.to_thread(path.read_text, encoding='utf-8')
    except Exception as e:
        logger.error(f"⚠️ Ошибка чтения {DB_PATH}: {e}")
        return {"users": {}}
        
    if not raw.strip():
        return {"users": {}}
        
    try:
        parsed = json.loads(raw)
        if not isinstance(parsed, dict) or "users" not in parsed:
            raise ValueError("bad structure")
        return parsed
    except (json.JSONDecodeError, ValueError) as e:
        logger.error(f"⚠️ Битый {DB_PATH}: {e}")
        try:
            # Переименовываем битый файл
            corrupt_path = Path(str(path) + ".corrupt")
            await asyncio.to_thread(path.replace, corrupt_path)
            logger.info(f"   Отложен в {corrupt_path}")
        except Exception:
            pass
        return {"users": {}}

async def _write_db(data: dict[str, Any]) -> None:
    """Атомарная запись через .tmp + rename."""
    path = Path(DB_PATH)
    tmp_path = Path(str(path) + ".tmp")
    
    # ensure_ascii=False чтобы русские ники сохранялись нормально
    json_str = json.dumps(data, ensure_ascii=False, indent=2)
    
    # Асинхронная запись
    await asyncio.to_thread(tmp_path.write_text, json_str, encoding='utf-8')
    await asyncio.to_thread(tmp_path.replace, path)

def _normalize_user(user_data: dict[str, Any], user_id: str) -> tuple[User, bool]:
    """
    Чинит поля юзера. Возвращает (объект User, был_ли_изменен).
    """
    changed = False
    
    # 1. Удаляем старые поля (Pydantic их проигнорирует, но почистим словарь)
    for key in ["allTimeBestHarvest", "allTimeBestCrop", "allTimeBestMutation", 
                "allTimeBestWeight", "weeklyChampionUntil", "weeklyChampionWeek", "caseCooldownUntil"]:
        if key in user_data:
            del user_data[key]
            changed = True

    # 2. Базовые проверки перед передачей в Pydantic
    if not user_data.get("ref_code"):
        user_data["ref_code"] = _generate_ref_code()
        changed = True
        
    if not user_data.get("created_at"):
        user_data["created_at"] = now()
        changed = True

    # 3. Проверка слотов (если пришел мусор — чистим)
    slots = user_data.get("slots", [])
    if not isinstance(slots, list):
        slots = []
        changed = True
        
    while len(slots) < START_SLOTS:
        slots.append(None)
        changed = True

    for i, slot in enumerate(slots):
        if slot is None: continue
        if not isinstance(slot, dict) or "crop" not in slot or "planted_at" not in slot:
            slots[i] = None
            changed = True
        elif slot["crop"] not in CROPS:
            slots[i] = None
            changed = True

    user_data["slots"] = slots

    # 4. Проверка лаборатории (Земля)
    upgrades = user_data.get("upgrades", {})
    land_level = upgrades.get("land", 0) if isinstance(upgrades, dict) else 0
    
    if land_level > 0:
        min_expected = min(START_SLOTS + land_level, SLOT_TOTAL_MAX)
        if len(user_data["slots"]) < min_expected:
            while len(user_data["slots"]) < min_expected:
                user_data["slots"].append(None)
            changed = True
            logger.info(f"[SLOTS] user={user_id} land={land_level} slots → {len(user_data['slots'])}")

    # 5. Создаем Pydantic модель (она сама проверит типы и подставит дефолты)
    try:
        user = User.model_validate(user_data)
    except Exception as e:
        logger.error(f"Ошибка валидации Pydantic для {user_id}: {e}")
        # Если совсем все плохо, создаем нового (чтобы не уронить бота)
        user = _new_user(user_id)
        changed = True

    return user, changed

async def get_user(user_id: str | int) -> User:
    user_id = str(user_id)
    
    async with _lock:
        db = await _read_db()
        raw_user = db["users"].get(user_id)

        if not raw_user:
            user = _new_user(user_id)
            db["users"][user_id] = user.model_dump()
            await _write_db(db)
            return user

        user, changed = _normalize_user(raw_user, user_id)
        
        if changed:
            db["users"][user_id] = user.model_dump()
            await _write_db(db)
            
        return user

async def save_user(user: User) -> None:
    """Сохраняет юзера в файл."""
    user_id = str(user.id)
    async with _lock:
        db = await _read_db()
        # model_dump() превращает класс User обратно в обычный dict для JSON
        db["users"][user_id] = user.model_dump()
        await _write_db(db)

async def delete_user(user_id: str | int) -> bool:
    """Удаляет юзера из базы и обнуляет referred_by у его рефералов."""
    user_id = str(user_id)
    
    async with _lock:
        db = await _read_db()
        if user_id not in db["users"]:
            return False

        del db["users"][user_id]

        # Обнуляем рефералов
        for uid, u_data in db["users"].items():
            if str(u_data.get("referred_by")) == user_id:
                u_data["referred_by"] = None

        await _write_db(db)
        return True

async def get_all_users() -> list[User]:
    db = await _read_db()
    users = []
    
    for raw_data in db["users"].values():
        try:
            user = User.model_validate(raw_data)
            users.append(user)
        except Exception as e:
            logger.error(f"Ошибка чтения игрока: {e}")
            
    return users

async def get_user_by_ref_code(ref_code: str) -> User | None:
    """Поиск юзера по реферальному коду."""
    db = await _read_db()
    for raw_data in db["users"].values():
        if raw_data.get("ref_code") == ref_code:
            return User.model_validate(raw_data)
    return None

async def backup_database() -> dict[str, Any]:
    """Возвращает резервную копию базы данных."""
    return await _read_db()

async def save_raw(data: dict[str, Any]) -> None:
    """Публичная запись готового словаря в базу (атомарно).

    Используется админ-командами, которые модифицируют базу целиком
    (/restore, /newpromo, /reset_stats).
    """
    await _write_db(data)
