from aiogram import Router

from .admin_router import router as admin_router
from .farm import router as farm_router
from .help import router as help_router
from .menu import router as menu_router
from .me import router as me_router
from .promo import router as promo_router
from .remind import router as remind_router
from .setnick import router as setnick_router
from .start import router as start_router
from .top import router as top_router
from .cancel import router as cancel_router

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