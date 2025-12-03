from fastapi import APIRouter
from .payments_pix import router as payments_router
from .sms_activate import router as sms_router
from .admin import router as admin_router

router = APIRouter()
router.include_router(payments_router, prefix="/payments", tags=["payments"])
router.include_router(sms_router, prefix="/sms", tags=["sms"])
router.include_router(admin_router, prefix="/admin", tags=["admin"])
