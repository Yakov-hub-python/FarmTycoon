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