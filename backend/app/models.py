from sqlalchemy import Column, Integer, String, DateTime, Numeric, ForeignKey, JSON, Boolean, Text
from sqlalchemy.sql import func
from .database import Base

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    telegram_id = Column(Integer, unique=True, index=True)
    username = Column(String)
    affiliate_code = Column(String, unique=True, index=True)
    referred_by = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Wallet(Base):
    __tablename__ = 'wallets'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), index=True)
    recarregado = Column(Numeric(18,6), default=0)
    recebido = Column(Numeric(18,6), default=0)
    resgatado = Column(Numeric(18,6), default=0)
    bonus_recarga = Column(Numeric(18,6), default=0)
    bonus_referencia = Column(Numeric(18,6), default=0)

class Transaction(Base):
    __tablename__ = 'transactions'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), index=True)
    type = Column(String)  # topup_pending, topup_completed, purchase, commission, payout
    amount = Column(Numeric(18,6))
    meta = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class ServiceCache(Base):
    __tablename__ = 'service_cache'
    id = Column(Integer, primary_key=True)
    key = Column(String, index=True)
    name = Column(String)
    country = Column(String)
    api_price = Column(Numeric(18,8))
    client_price = Column(Numeric(18,8))
    meta = Column(JSON)

class Activation(Base):
    __tablename__ = 'activations'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), index=True)
    service_key = Column(String)
    country = Column(String)
    api_activation_id = Column(String, unique=True, index=True)
    number = Column(String)
    status = Column(String)
    cost_api = Column(Numeric(18,8))
    cost_client = Column(Numeric(18,8))
    meta = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
