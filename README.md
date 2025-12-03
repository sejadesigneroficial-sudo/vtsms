# SMS Bot (Full) - FastAPI + aiogram + MercadoPago PIX + sms-activate

This package contains a full starter project for:
- Telegram bot (aiogram)
- Backend API (FastAPI) with Mercado Pago PIX integration (create PIX charge + webhook)
- sms-activate integration wrapper (buy numbers, get status)
- Async SQLAlchemy models (Postgres) for user wallets, transactions and activations
- Docker Compose for easy deployment

## Quick start (development)

1. Copy `.env.example` to `.env` and fill required keys (BOT_TOKEN, MP_ACCESS_TOKEN, DATABASE_URL, SMS_ACTIVATE_KEY, BASE_URL).
2. Build and run with Docker Compose:
   ```
   docker-compose build
   docker-compose up -d
   ```
3. Initialize the database (run inside backend container or locally):
   ```
   docker-compose exec backend python /app/scripts/create_db.py
   ```
4. Check backend at http://localhost:8000 and Bot logs for bot activity.

## Notes
- Webhook: configure Mercado Pago webhook URL to `https://YOUR_DOMAIN/api/webhook/payment`
- The webhook endpoint fetches payment details from Mercado Pago to confirm status before crediting wallets.
- The sms-activate wrapper uses the public handler API: adapt parsing to the specific provider responses.
- MARKUP is applied to topup amounts before creating a charge (default 1.10 = +10%).

## Files of interest
- backend/app/main.py
- backend/app/payments_pix.py
- backend/app/sms_activate.py
- backend/app/models.py
- backend/app/services.py
- bot/bot.py

If you want, I can also:
- Deploy this to your Ubuntu server (help step-by-step)
- Add TLS/NGINX config and automatic certs
- Integrate additional gateways (Gerencianet, Asaas)
