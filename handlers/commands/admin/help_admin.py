import logging

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from utils.funcs import is_admin

logger = logging.getLogger(__name__)
router = Router(name='admin_help')


ADMIN_HELP = (
    '<b>🛠 АДМИН-ПАНЕЛЬ</b>\n\n'
    'Все команды доступны только администратору.\n'
    'Аргументы указываются через пробел: <code>/команда arg1 arg2</code>\n\n'

    '━━━━━━━━━━━━━━━━━━━━\n'
    '<b>📊 Статистика</b>\n'
    '━━━━━━━━━━━━━━━━━━━━\n'
    '<code>/stats</code>\n'
    '<i>Полная сводка по базе:</i> игроки, экономика, VIP, рефералы.\n\n'

    '━━━━━━━━━━━━━━━━━━━━\n'
    '<b>👤 Игроки</b>\n'
    '━━━━━━━━━━━━━━━━━━━━\n'
    '<code>/find &lt;ID | @username | ник&gt;</code>\n'
    '<i>Карточка игрока:</i> баланс, VIP, слоты, прокачка, рефералы.\n'
    '├ <code>/find 5685152704</code>\n'
    '├ <code>/find @DeD</code>\n'
    '└ <code>/find долбабіб</code>\n\n'

    '<code>/setnick &lt;ID&gt; &lt;НовыйНик&gt;</code>\n'
    '<i>Сменить ник игроку (работает только по ID).</i>\n'
    '└ <code>/setnick 5685152704 Игрок</code>\n\n'

    '<code>/delete_user &lt;ID | @username | ник&gt; [confirm]</code>\n'
    '<i>Удаление игрока навсегда.</i> Без <code>confirm</code> — покажет карточку.\n'
    '├ <code>/delete_user 123456</code>\n'
    '└ <code>/delete_user 123456 confirm</code>\n\n'

    '━━━━━━━━━━━━━━━━━━━━\n'
    '<b>💰 Экономика</b>\n'
    '━━━━━━━━━━━━━━━━━━━━\n'
    '<code>/give_admin &lt;coins|vip&gt; &lt;сумма&gt; &lt;ИГРОК&gt;</code>\n'
    '<i>Выдать одному игроку.</i> Работает по reply без указания игрока.\n'
    '├ <code>/give_admin coins 5000 @DeD</code>\n'
    '├ <code>/give_admin vip 3 123456789</code>\n'
    '├ <code>/give_admin 5000 долбабіб</code> <i>(старый формат = coins)</i>\n'
    '└ <code>/give_admin coins 5000</code> <i>(ответом на сообщение)</i>\n\n'

    '<code>/giveall &lt;coins|vip&gt; &lt;сумма&gt;</code>\n'
    '<i>Выдать ВСЕМ игрокам.</i> Делает бэкап перед выдачей.\n'
    '├ Лимиты: coins ≤ 100K, vip ≤ 30 дней\n'
    '├ <code>/giveall coins 500</code>\n'
    '└ <code>/giveall vip 3</code>\n\n'

    '━━━━━━━━━━━━━━━━━━━━\n'
    '<b>🎟 Промокоды</b>\n'
    '━━━━━━━━━━━━━━━━━━━━\n'
    '<code>/newpromo &lt;КОД&gt; &lt;vip|coins&gt; &lt;кол-во&gt; [лимит]</code>\n'
    '<i>Создать промокод.</i> Без лимита = безлимит.\n'
    '├ <code>/newpromo XMAS vip 3 50</code>\n'
    '└ <code>/newpromo GIFT coins 10000</code>\n\n'

    '<code>/delpromo &lt;КОД&gt;</code>\n'
    '└ <i>Удалить промокод.</i> Пример: <code>/delpromo XMAS</code>\n\n'

    '<code>/promos</code>\n'
    '└ <i>Список всех промокодов с прогрессом использования.</i>\n\n'

    '━━━━━━━━━━━━━━━━━━━━\n'
    '<b>⚙️ Система</b>\n'
    '━━━━━━━━━━━━━━━━━━━━\n'
    '<code>/say &lt;текст&gt;</code>\n'
    '<i>Рассылка всем игрокам.</i> Поддерживает HTML.\n'
    '└ <code>/say Обновление V2.4 уже вышло!</code>\n\n'

    '<code>/backup</code>\n'
    '<i>Скачать бэкап базы.</i> Бот пришлёт файл .json.\n\n'

    '<code>/restore</code>\n'
    '<i>Восстановить базу из бэкапа.</i> Ответь на сообщение с файлом.\n'
    '└ <code>Ответ на .json файл → /restore</code>\n\n'

    '<code>/reset_stats</code>\n'
    '<i>Сбросить рекорды урожая.</i> Делает бэкап автоматически.\n\n'

    '━━━━━━━━━━━━━━━━━━━━\n'
    '💡 <b>Подсказка:</b> везде, где можно указать «ИГРОК», '
    'работает ID, @username или ник. Если игроков несколько — бот попросит уточнить ID.'
)


@router.message(Command('admin'))
async def admin_help_handler(message: Message) -> None:
    if not is_admin(message.from_user.id):  # type: ignore
        return

    await message.reply(ADMIN_HELP, parse_mode='HTML')