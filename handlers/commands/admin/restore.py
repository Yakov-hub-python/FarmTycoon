import asyncio
import json
import logging
from pathlib import Path

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from db import save_raw

import config
from utils.funcs import is_admin

logger = logging.getLogger(__name__)

MAX_FILE_SIZE = 20 * 1024 * 1024  # Лимит Telegram Bot API

router = Router(name='restore')


async def _write_raw(path: Path, text: str) -> None:
    '''Атомарная запись сырого текста: tmp + rename.'''
    tmp = path.with_suffix(path.suffix + '.tmp')
    await asyncio.to_thread(tmp.write_text, text, encoding='utf-8')
    await asyncio.to_thread(tmp.replace, path)


@router.message(Command('restore'))
async def restore_handler(message: Message) -> None:
    '''Команда /restore — восстанавливает базу из JSON-файла (ответом на сообщение с файлом).'''
    if not is_admin(message.from_user.id): #type: ignore
        await message.reply('⛔ Доступ запрещён')
        return

    # 1. Проверяем, что команда вызвана ответом на сообщение
    replied = message.reply_to_message
    if not replied:
        await message.reply(
            '❌ Ответь на сообщение с файлом бэкапа командой /restore.\n\n'
            'Как это делается:\n'
            '1. Найди в чате сообщение с бэкапом (файл .json)\n'
            '2. Свайпни по нему влево (или правая кнопка мыши)\n'
            '3. Выбери «Ответить»\n'
            '4. Напиши /restore'
        )
        return

    # 2. Проверяем, что в replied есть документ
    doc = replied.document
    if not doc:
        await message.reply('❌ В сообщении, на которое ты ответил, нет файла')
        return

    # 3. Проверяем расширение
    if not doc.file_name or not doc.file_name.lower().endswith('.json'):
        await message.reply('❌ Файл должен быть .json')
        return

    # 4. Проверяем размер (Telegram Bot API даёт скачать до 20 МБ)
    if doc.file_size and doc.file_size > MAX_FILE_SIZE:
        await message.reply('❌ Файл больше 20 МБ, Telegram не даст его скачать')
        return

    logger.info('📥 [RESTORE] Запрос от %s, файл %s', message.from_user.id, doc.file_name) #type: ignore

    # 5. Скачиваем файл (aiogram сам разбирается с getFile/getFileLink)
    try:
        buf = await message.bot.download(doc)  # type: ignore[arg-type]
        raw = buf.read().decode('utf-8')  # type: ignore[union-attr]
    except Exception as e:
        logger.error('❌ [RESTORE] Не удалось скачать файл: %s', e)
        await message.reply('❌ Не удалось скачать файл с сервера Telegram. Попробуй ещё раз.')
        return

    # 6. Проверяем, что это валидный JSON
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as e:
        logger.error('❌ [RESTORE] Битый JSON: %s', e)
        await message.reply('❌ Файл не является валидным JSON')
        return

    # 7. Проверяем структуру
    if not isinstance(parsed, dict) or 'users' not in parsed:
        await message.reply('❌ Неверный формат бэкапа: нет поля users')
        return

    user_count = len(parsed['users'])
    db_path = Path(config.DB_PATH)

    # 8. Резервная копия текущей базы
    try:
        await asyncio.to_thread(db_path.replace, Path(str(db_path) + '.before_restore'))
        logger.info('📀 [RESTORE] Резервная копия: %s.before_restore', db_path)
    except FileNotFoundError:
        pass  # Файла ещё не было — ничего страшного
    except OSError as e:
        logger.warning('⚠️ [RESTORE] Не удалось создать резервную копию: %s', e)

    # 9. Записываем восстановленные данные (атомарно, как весь db.py)
    try:
        await save_raw(parsed)
    except OSError as e:
        logger.error('❌ [RESTORE] Ошибка записи: %s', e)
        await message.reply('❌ Не удалось записать файл базы')
        return


    logger.info('✅ [RESTORE] Готово: %s юзеров из %s', user_count, doc.file_name)

    await message.reply(
        f'✅ <b>База восстановлена!</b>\n\n'
        f'📁 Файл: <code>{doc.file_name}</code>\n'
        f'👥 Юзеров: {user_count}\n'
        f'📀 Старая база сохранена как <code>{config.DB_PATH}.before_restore</code>',
        parse_mode='HTML',
    )
