import re
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: Optional[EmailStr] = None
    mobile: Optional[str] = None
    password: str = Field(..., min_length=6, max_length=72)

    @field_validator("mobile")
    @classmethod
    def validate_mobile(cls, v):
        if v and not re.match(r"^\+?\d{10,14}$", v):
            raise ValueError("Invalid mobile number format")
        return v


class UserProfileUpdate(BaseModel):
    email: Optional[EmailStr] = None
    mobile: Optional[str] = None

    @field_validator("mobile")
    @classmethod
    def validate_mobile(cls, v):
        if v and not re.match(r"^\+?\d{10,14}$", v):
            raise ValueError("Invalid mobile number format")
        return v


class UserLogin(BaseModel):
    identifier: str
    password: str


class OTPRequest(BaseModel):
    identifier: str
    otp_type: str


class OTPVerify(BaseModel):
    identifier: str
    otp_code: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: Optional[str]
    mobile: Optional[str]
    cash_balance: float
    is_verified: bool
    is_admin: bool = False
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PortfolioItem(BaseModel):
    symbol: str
    quantity: int
    avg_buy_price: float
    current_price: Optional[float] = None
    total_value: Optional[float] = None
    profit_loss: Optional[float] = None
    profit_loss_percent: Optional[float] = None

    model_config = ConfigDict(from_attributes=True)


class TradeRequest(BaseModel):
    symbol: str = Field(..., min_length=1, max_length=15)
    quantity: int = Field(..., gt=0, le=100000)


class TransactionResponse(BaseModel):
    id: int
    symbol: str
    transaction_type: str
    quantity: int
    price: float
    total_amount: float
    timestamp: datetime

    model_config = ConfigDict(from_attributes=True)


class StockPrice(BaseModel):
    symbol: str
    name: Optional[str] = None
    sector: Optional[str] = None
    exchange: Optional[str] = None
    price: float
    open: Optional[float] = None
    high: Optional[float] = None
    low: Optional[float] = None
    change: float
    change_percent: float
    volume: int
    timestamp: datetime


class StockPredictionResponse(BaseModel):
    symbol: str
    current_price: float
    predicted_price: float
    confidence: float
    trend: str
    prediction_date: datetime

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse


class TokenData(BaseModel):
    username: Optional[str] = None