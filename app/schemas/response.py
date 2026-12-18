from pydantic import BaseModel
from typing import Literal


class SuccessResponse(BaseModel):
    ok: Literal[True] = True
    data: dict


class ErrorDetail(BaseModel):
    code: Literal[
        "forbidden",
        "not_found",
        "invalid_request",
        "needs_clarification"
    ]
    message: str


class ErrorResponse(BaseModel):
    ok: Literal[False] = False
    error: ErrorDetail