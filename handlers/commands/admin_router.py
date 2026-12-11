from aiogram import Router

from .admin.backup import router as backup_router
from .admin.restore import router as restore_router
from .admin.delete_user import router as delete_router
from .admin.give_admin import router as give_router
from .admin.promo import router as promo_router
from .admin.reset import router as reset_router
from .admin.say import router as say_router
from .admin.stats import router as stats_router
from .admin.find import router as find_router
from .admin.help_admin import router as admin_help_router
from .admin.setnick import router as setnick_router

router = Router(name='register_admin_commands')

router.include_routers(
    backup_router, restore_router,
    delete_router, give_router,
    promo_router, reset_router,
    say_router, stats_router,
    find_router, admin_help_router,
    setnick_router
)