import logging
from typing import cast
from aiogram.types import Message, InaccessibleMessage
from aiogram.exceptions import TelegramBadRequest
from config import ADMIN_ID

logger = logging.getLogger(__name__)

async def safe_edit(message: Message | InaccessibleMessage | None, text: str, **kwargs) -> None:
    '''
    Безопасно редактирует сообщение, даже если оно могло устареть.
    '''
    if message is None or isinstance(message, InaccessibleMessage):
        return

    try:
        await message.edit_text(text, **kwargs)
    except TelegramBadRequest as e:
        err = str(e).lower()
        if 'message is not modified' in err:
            return
        if 'message to edit not found' in err or "message can't be edited" in err:
            await message.answer(text, **kwargs)
            return
        logger.error('editMessageText: %s', e)

def is_admin(user_id: int | str) -> bool:
    return str(user_id) == ADMIN_ID

from models import User


def parse_int(raw: str | None) -> int | None:
    """Аналог parseInt: возвращает int или None."""
    if raw is None:
        return None
    try:
        return int(raw)
    except ValueError:
        return None


def find_users(query: str, users: list[User]) -> list[User]:
    """
    Ищет игроков по ID, @username или нику.

    :param query: Строка запроса (ID / @username / ник)
    :param users: Список всех игроков
    :return: Найденные игроки (0, 1 или больше)
    """
    query = query.strip()
    if not query:
        return []

    # Поиск по ID
    if query.isdigit():
        return [u for u in users if str(u.id) == query]

    # Поиск по @username или нику
    q = query.lstrip('@').lower()
    result: list[User] = []
    for u in users:
        if (u.username or '').lower() == q:
            result.append(u)
            continue
        nickname = (u.nickname or '').lower()
        if nickname == q and nickname not in ('игрок', 'unknown'):
            result.append(u)
    return result