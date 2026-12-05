from aiogram import Router

from commands.admin_router import router as admin_router
from commands.farm import router as farm_router
from commands.help import router as help_router
from commands.menu import router as menu_router
from commands.me import router as me_router
from commands.promo import router as promo_router
from commands.remind import router as remind_router
from commands.setnick import router as setnick_router
from commands.start import router as start_router
from commands.top import router as top_router
from commands.cancel import router as cancel_router

router = Router(name='register_commands')

router.include_routers(
    admin_router,
    start_router,
    help_router,
    me_router,
    menu_router,
    farm_router,
    top_router,
    promo_router,
    remind_router,
    setnick_router,
    cancel_router
)