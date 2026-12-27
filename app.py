from decimal import Decimal, InvalidOperation
from typing import Optional

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field


class AddAmountsRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    first_amount: Optional[Decimal] = Field(
        None, alias="firstAmount", description="First amount to add."
    )
    second_amount: Optional[Decimal] = Field(
        None, alias="secondAmount", description="Second amount to add."
    )


class AddAmountsResponse(BaseModel):
    firstAmount: Decimal
    secondAmount: Decimal
    total: Decimal


class ErrorResponse(BaseModel):
    message: str


app = FastAPI(title="Amount Total API")


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    # FastAPI validates and parses JSON before the endpoint runs. Map any
    # malformed/missing/non-numeric input to the same clear 400 the .NET API
    # returned, including decimal overflow/invalid values.
    return JSONResponse(
        status_code=400,
        content={
            "message": "Invalid request body. Expected JSON with numeric firstAmount and secondAmount fields."
        },
    )


@app.get("/health")
async def health():
    return {"status": "Healthy"}


@app.post(
    "/api/add",
    response_model=AddAmountsResponse,
    responses={400: {"model": ErrorResponse}},
)
async def add_amounts(request: AddAmountsRequest):
    if request.first_amount is None or request.second_amount is None:
        return JSONResponse(
            status_code=400,
            content={
                "message": "A JSON body with numeric firstAmount and secondAmount fields is required."
            },
        )

    try:
        total = request.first_amount + request.second_amount
    except (InvalidOperation, OverflowError):
        return JSONResponse(
            status_code=400,
            content={
                "message": "The sum of the two amounts exceeds the supported decimal range."
            },
        )

    return AddAmountsResponse(
        firstAmount=request.first_amount,
        secondAmount=request.second_amount,
        total=total,
    )
