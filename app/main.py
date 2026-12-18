from fastapi import FastAPI
from app.core.database import reset_data
from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from app.core.exceptions import ToolException
from app.schemas.response import ErrorResponse, ErrorDetail

from app.routes.tools import router

app = FastAPI(
    title="Alcovia Assistant Tools",
    version="1.0.0"
)

app.include_router(router)


@app.get("/")
def health_check():
    return {"status": "running"}

@app.post("/reset")
def reset():
    reset_data()
    return {"ok": True, "data": {}}


@app.exception_handler(ToolException)
async def tool_error_handler(request: Request, exc: ToolException):
    return JSONResponse(
        content=ErrorResponse(
            error=ErrorDetail(
                code=exc.code,
                message=exc.message
            )
        ).model_dump()
    )


@app.exception_handler(RequestValidationError)
async def validation_error_handler(
    request: Request, exc: RequestValidationError
):
    return JSONResponse(
        content=ErrorResponse(
            error=ErrorDetail(
                code="invalid_request",
                message="Invalid request parameters."
            )
        ).model_dump()
    )