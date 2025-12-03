import os
import base64
import io
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.utils import executor
from dotenv import load_dotenv
import httpx

load_dotenv()
TOKEN = os.getenv('BOT_TOKEN','')
API_BASE = os.getenv('BASE_URL','http://localhost:8000') + '/api'
bot = Bot(token=TOKEN)
dp = Dispatcher(bot)

# Simple in-memory user registry for demo (production must use DB)
USERS = {}

@dp.message_handler(commands=['start'])
async def cmd_start(m: types.Message):
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add('📥 Receber SMS', '💳 Recarga (PIX)')
    kb.add('🔎 Procurar Serviço', '🧾 Histórico')
    kb.add('👥 Afiliado', '⚙️ Saldo')
    await m.answer('Bem-vindo! Escolha uma opção:', reply_markup=kb)
    # ensure user exists in USERS
    USERS.setdefault(m.from_user.id, {'wallet': {'recarregado':0,'recebido':0,'resgatado':0,'bonus_recarga':0,'bonus_referencia':0}})

@dp.message_handler(lambda m: m.text == '💳 Recarga (PIX)')
async def cmd_recharge(m: types.Message):
    await m.answer('Digite o valor da recarga em BRL (ex: 10.50):')

    @dp.message_handler()
    async def got_amount(msg: types.Message):
        try:
            amount = float(msg.text.strip().replace(',','.'))
        except:
            await msg.answer('Valor inválido. Digite novamente (ex: 10.50).')
            return
        await msg.answer('Gerando cobrança PIX via Mercado Pago...')
        async with httpx.AsyncClient() as client:
            resp = await client.post(f"{API_BASE}/payments/create_pix", json={"user_id": msg.from_user.id, "amount": amount})
            if resp.status_code != 200:
                await msg.answer('Erro ao gerar cobrança: ' + resp.text)
                return
            data = resp.json()
        b64 = data.get('qr_image_base64')
        qr_text = data.get('qr_text')
        tx_id = data.get('tx_id')
        if b64:
            img_bytes = base64.b64decode(b64)
            bio = io.BytesIO(img_bytes)
            bio.name = 'pix.png'
            bio.seek(0)
            await msg.answer_photo(photo=bio, caption=f'PIX - Pague usando seu app bancário. Valor: R${amount:.2f}\nTX: {tx_id}')
        elif qr_text:
            await msg.answer(
    "PIX (texto):\n"
    "```\n"
    f"{pix_code}\n"
    "```"
)

{qr_text}
```', parse_mode='Markdown')
        else:
            await msg.answer('Falha ao obter QR da API.')
        await msg.answer('Aguarde confirmação automática. Você será notificado quando o pagamento for confirmado.')

@dp.message_handler(lambda m: m.text == '📥 Receber SMS')
async def cmd_receive_sms(m: types.Message):
    # Example: ask for service
    await m.answer('Escolha o serviço (ex: wa, tg, vk) ou digite "lista" para ver exemplos.')

    @dp.message_handler()
    async def choose_service(msg: types.Message):
        svc = msg.text.strip()
        if svc.lower() == 'lista':
            await msg.answer('Exemplos: wa (Whatsapp), tg (Telegram), vk (vk.com)')
            return
        # Call backend to buy number
        async with httpx.AsyncClient() as client:
            resp = await client.post(f"{API_BASE}/sms/buy", params={'service': svc})
            await m.answer('Resposta do provedor: ' + resp.text)

@dp.message_handler(lambda m: m.text == '⚙️ Saldo')
async def show_balance(m: types.Message):
    u = USERS.get(m.from_user.id)
    w = u['wallet']
    await m.answer(f"Saldo Recarregado: R${w['recarregado']:.2f}\nSaldo Recebido: R${w['recebido']:.2f}\nSaldo Resgatado: R${w['resgatado']:.2f}\nBônus (Recarga): R${w['bonus_recarga']:.2f}\nBônus (Ref): R${w['bonus_referencia']:.2f}")

if __name__ == '__main__':
    executor.start_polling(dp, skip_updates=True)
