from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import uuid
import os

app = FastAPI(title="Core Banking Payment Validator", version="1.0.0")

class PaymentRequest(BaseModel):
    account_id: str = Field(..., min_length=8, max_length=20)
    amount: float = Field(..., gt=0, le=1000000)
    currency: str = Field(..., pattern="^(INR|USD|EUR)$")

@app.get("/healthz")
def health_check():
    return {"status": "healthy", "env": os.getenv("BANK_ENV", "prod")}

@app.post("/api/v1/payments/validate")
def validate_payment(tx: PaymentRequest):
    if tx.amount > 500000 and tx.currency == "INR":
        return {
            "transaction_id": str(uuid.uuid4()),
            "status": "HOLD_FOR_AML_REVIEW",
            "compliance_rule": "RBI_HIGH_VALUE_TX"
        }
    return {
        "transaction_id": str(uuid.uuid4()),
        "status": "APPROVED",
        "compliance_rule": "PCI_DSS_STANDARD"
    }
