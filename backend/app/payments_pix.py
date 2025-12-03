import base64
import io
from decimal import Decimal
from fastapi import APIRouter, Request, HTTPException, Header
from fastapi.responses import JSONResponse
import httpx
import qrcode
from sqlalchemy import select, update
from .database import AsyncSessionLocal
from .models import Transaction, Wallet, User
from .config import settings

router = APIRouter()

MP_BASE = "https://api.mercadopago.com"

async def create_mercadopago_pix(amount: Decimal, reference_id: str, user_id: int):
    token = settings.MP_ACCESS_TOKEN
    if not token:
        raise Exception("MP_ACCESS_TOKEN not configured")
    url = f"{MP_BASE}/v1/payments"
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    payload = {
        "transaction_amount": float(amount),
        "payment_method_id": "pix",
        "notification_url": f"{settings.BASE_URL}/api/payments/webhook",
        "external_reference": reference_id,
        "payer": {
            "email": f"user_{user_id}@example.com"
        }
    }
    async with httpx.AsyncClient(timeout=30.0) as client:
        r = await client.post(url, json=payload, headers=headers)
        if r.status_code not in (200,201):
            raise Exception(f"MP create payment failed: {r.status_code} - {r.text}")
        data = r.json()
    poi = data.get("point_of_interaction", {}).get("transaction_data", {})
    qr_text = poi.get("qr_code") or poi.get("qr_code_text") or None
    qr_b64 = poi.get("qr_code_base64") or None
    return {"raw": data, "qr_text": qr_text, "qr_base64": qr_b64, "id": data.get("id")}

@router.post('/create_pix')
async def create_pix(body: dict):
    """Body: { "user_id": int, "amount": "12.50" }"""
    try:
        user_id = int(body.get('user_id'))
        amount = Decimal(str(body.get('amount')))
    except Exception as e:
        raise HTTPException(status_code=400, detail='Invalid body: user_id and amount required') from e

    client_amount = (amount * Decimal(str(settings.MARKUP))).quantize(Decimal('0.01'))

    async with AsyncSessionLocal() as db:
        # create pending tx
        tx = Transaction(user_id=user_id, type='topup_pending', amount=client_amount, meta={'provider': 'mercadopago'})
        db.add(tx)
        await db.commit()
        await db.refresh(tx)
        reference_id = f"topup-{tx.id}"

    try:
        charge = await create_mercadopago_pix(client_amount, reference_id, user_id)
    except Exception as e:
        # mark tx as error
        async with AsyncSessionLocal() as db:
            q = await db.execute(select(Transaction).where(Transaction.id == tx.id))
            obj = q.scalar_one()
            obj.type = 'topup_error'
            obj.meta = {'error': str(e)}
            await db.commit()
        raise HTTPException(status_code=500, detail=str(e))

    if charge.get('qr_base64'):
        return {'qr_image_base64': charge.get('qr_base64'), 'qr_text': charge.get('qr_text'), 'tx_id': tx.id}
    elif charge.get('qr_text'):
        img = qrcode.make(charge.get('qr_text'))
        buf = io.BytesIO()
        img.save(buf, format='PNG')
        b64 = base64.b64encode(buf.getvalue()).decode()
        return {'qr_image_base64': b64, 'qr_text': charge.get('qr_text'), 'tx_id': tx.id}
    else:
        return JSONResponse(status_code=500, content={'error': 'Mercado Pago did not return QR data', 'raw': charge.get('raw')})

@router.post('/webhook')
async def mp_webhook(request: Request, x_signature: str | None = Header(None)):
    # Basic webhook to fetch payment and confirm status
    body = await request.json()
    # Mercado Pago may send topic/resource structure
    resource = body.get('data') or body.get('resource') or body
    mp_id = None
    if isinstance(resource, dict):
        mp_id = resource.get('id') or resource.get('payment', {}).get('id') or resource.get('data', {}).get('id')
    if not mp_id:
        mp_id = body.get('id')
    if not mp_id:
        return {'ok': False, 'msg': 'no id'}

    token = settings.MP_ACCESS_TOKEN
    async with httpx.AsyncClient() as client:
        r = await client.get(f"{MP_BASE}/v1/payments/{mp_id}", headers={"Authorization": f"Bearer {token}"})
        if r.status_code != 200:
            return {'ok': False, 'msg': 'failed to fetch payment', 'status_code': r.status_code}
        pay = r.json()
    status = pay.get('status')
    # If approved/paid credit user's wallet. Here we expect external_reference like 'topup-<txid>'
    ext_ref = pay.get('external_reference') or (pay.get('metadata') or {}).get('external_reference')
    tx_id = None
    if isinstance(ext_ref, str) and ext_ref.startswith('topup-'):
        try:
            tx_id = int(ext_ref.split('-',1)[1])
        except:
            tx_id = None

    if status and status.lower() in ('approved','paid','success','completed'):
        if tx_id:
            async with AsyncSessionLocal() as db:
                q = await db.execute(select(Transaction).where(Transaction.id == tx_id))
                tx = q.scalar_one_or_none()
                if not tx:
                    return {'ok': False, 'msg': 'tx not found'}
                # credit wallet
                q2 = await db.execute(select(Wallet).where(Wallet.user_id == tx.user_id))
                wallet = q2.scalar_one_or_none()
                if not wallet:
                    wallet = Wallet(user_id=tx.user_id, recarregado=tx.amount)
                    db.add(wallet)
                else:
                    wallet.recarregado = (wallet.recarregado or 0) + tx.amount
                tx.type = 'topup_completed'
                tx.meta = {'mp_payment': pay}
                await db.commit()
                return {'ok': True, 'msg': 'credited', 'tx_id': tx.id}
        else:
            return {'ok': False, 'msg': 'no tx_id in external_reference'}
    return {'ok': True, 'msg': 'event received', 'status': status}
