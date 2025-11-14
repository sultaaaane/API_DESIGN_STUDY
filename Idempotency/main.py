from fastapi import FastAPI, Request, Header, HTTPException
from pydantic import BaseModel
from typing import Union
import uuid
import time

app = FastAPI()


class PaymentRequest(BaseModel):
    currency: str
    amount: float


class PaymentResponse(BaseModel):
    id: str
    currency: str
    amount: float
    status: str


caching: dict[str, dict] = {}

DUE_TIME = 30


@app.post("/pay")
def pay_groceries(
    request: Request,
    paymentInfo: PaymentRequest,
    idempotency_key: Union[str, None] = Header(default=None),
) -> PaymentResponse:

    if not idempotency_key:
        raise HTTPException(status_code=400, detail="Missing idempotency key")

    now = time.time()

    if idempotency_key in caching:
        if now - caching[idempotency_key]["time"] >= DUE_TIME:
            del caching[idempotency_key]
        else:
            return caching[idempotency_key]
    paymentId = str(uuid.uuid4)
    payment_response = {
        "id": paymentId,
        "currency": paymentInfo.currency,
        "amount": paymentInfo.amount,
        "status": "Success",
        "time": now,
    }
    print(payment_response)
    caching[idempotency_key] = payment_response
    return payment_response
