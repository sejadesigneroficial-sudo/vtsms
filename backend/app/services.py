import httpx
from decimal import Decimal
from .config import settings

SMS_API = settings.SMS_ACTIVATE_API
API_KEY = settings.SMS_ACTIVATE_KEY

async def sms_api_request(action: str, params: dict = None):
    params = params or {}
    payload = {"api_key": API_KEY, **params}
    payload["action"] = action
    async with httpx.AsyncClient(timeout=25.0) as client:
        r = await client.get(SMS_API, params=payload)
        r.raise_for_status()
        return r.text

async def get_prices():
    # Simplified: call getPrices or similar method from sms-activate
    try:
        text = await sms_api_request('getPrices', {})
        return text
    except Exception as e:
        return {"error": str(e)}

async def buy_number(service: str, country: int = 0):
    params = {"service": service}
    if country:
        params['country'] = country
    text = await sms_api_request('getNumber', params)
    return text

def apply_markup(api_price: Decimal):
    return (api_price * Decimal(str(settings.MARKUP))).quantize(Decimal('0.0001'))
