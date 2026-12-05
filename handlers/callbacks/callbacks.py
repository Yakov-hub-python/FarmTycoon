from aiogram import Router

from .farm import router as farm_router
from .shop import router as shop_router
from .lab import router as lab_router
from .menu import router as menu_router
from .help import router as help_router
from .me import router as me_router
from .titles import router as titles_router
from .top import router as top_router
from .remind import router as remind_router
from .ref import router as ref_router
from .lootbox import router as lootbox_router
from .daily import router as daily_router

router = Router(name='register_callbacks')

router.include_routers(
    farm_router, shop_router, 
    lab_router, menu_router,
    help_router, me_router,
    titles_router, top_router,
    remind_router, ref_router,
    lootbox_router, daily_router
)