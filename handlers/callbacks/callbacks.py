from aiogram import Router

from callbacks.farm import router as farm_router
from callbacks.shop import router as shop_router
from callbacks.lab import router as lab_router
from callbacks.menu import router as menu_router
from callbacks.help import router as help_router
from callbacks.me import router as me_router
from callbacks.titles import router as titles_router
from callbacks.top import router as top_router
from callbacks.remind import router as remind_router
from callbacks.ref import router as ref_router
from callbacks.lootbox import router as lootbox_router
from callbacks.daily import router as daily_router

router = Router(name='register_callbacks')

router.include_routers(
    farm_router, shop_router, 
    lab_router, menu_router,
    help_router, me_router,
    titles_router, top_router,
    remind_router, ref_router,
    lootbox_router, daily_router
)