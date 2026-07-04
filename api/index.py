from fastapi import FastAPI
from pydantic import BaseModel
import re

app = FastAPI()


class ExtractRequest(BaseModel):
    text: str


class ExtractResponse(BaseModel):
    vendor: str
    amount: float
    currency: str
    date: str


@app.get("/")
def home():
    return {"message": "Invoice Extractor API"}


@app.post("/extract", response_model=ExtractResponse)
def extract(req: ExtractRequest):

    text = req.text.strip()

    if not text:
        return {
            "vendor": "",
            "amount": 0.0,
            "currency": "",
            "date": ""
        }

    # Vendor = first non-empty line
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    vendor = lines[0] if lines else ""

    # Currency
    currency_match = re.search(
        r"\b(USD|EUR|GBP)\b",
        text,
        re.IGNORECASE
    )

    currency = (
        currency_match.group(1).upper()
        if currency_match
        else ""
    )

    # Date
    date_match = re.search(
        r"\d{4}-\d{2}-\d{2}",
        text
    )

    date = (
        date_match.group(0)
        if date_match
        else ""
    )

    # Amount
    amount = 0.0

    # Try to find amount after words like Amount, Total, Due
    amount_match = re.search(
        r"(?i)(?:amount|total|due)[^0-9]*([0-9]+(?:\.[0-9]+)?)",
        text
    )

    if amount_match:
        amount = float(amount_match.group(1))
    else:
        # Fallback: find first number that's not part of a date
        nums = re.findall(r"\d+(?:\.\d+)?", text)

        for n in nums:
            if not re.match(r"20\d{2}", n):
                amount = float(n)
                break

    return {
        "vendor": vendor,
        "amount": amount,
        "currency": currency,
        "date": date
    }