from fastapi import APIRouter, HTTPException
from .services import buy_number, get_prices
from decimal import Decimal

router = APIRouter()

@router.get('/prices')
async def prices():
    return await get_prices()

@router.post('/buy')
async def buy(service: str, country: int = 0):
    try:
        resp = await buy_number(service, country)
        return {"result": resp}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
