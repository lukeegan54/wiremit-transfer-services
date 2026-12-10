"""One consistent JSON error shape for every failure.

    {"error": {"code": "VALIDATION_ERROR", "message": "...", "details": [{"field": "amount", "message": "..."}]}}
"""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from psycopg import OperationalError
from psycopg_pool import PoolTimeout


class ApiError(Exception):
    status_code = 500
    code = "INTERNAL_ERROR"

    def __init__(self, message: str, details: list[dict] | None = None):
        super().__init__(message)
        self.message = message
        self.details = details or []


class ValidationFailed(ApiError):
    status_code = 400
    code = "VALIDATION_ERROR"


class NotFound(ApiError):
    status_code = 404
    code = "NOT_FOUND"


class Conflict(ApiError):
    status_code = 409
    code = "CONFLICT"


def error_response(status_code: int, code: str, message: str, details: list[dict] | None = None) -> JSONResponse:
    body: dict = {"code": code, "message": message}
    if details:
        body["details"] = details
    return JSONResponse(status_code=status_code, content={"error": body})


def _field_name(loc: tuple) -> str | None:
    parts = [str(p) for p in loc if p not in ("body", "path", "query")]
    return ".".join(parts) or None


def _friendly(err: dict) -> tuple[str | None, str]:
    """Turn a FastAPI/pydantic error into (field, readable message)."""
    kind, loc = err.get("type", ""), tuple(err.get("loc", ()))
    if kind.startswith("json_invalid"):
        return None, "request body is not valid JSON"
    if kind in ("dict_type", "model_attributes_type"):
        return None, "request body must be a JSON object"
    if loc and loc[0] == "path":
        return _field_name(loc), "must be a positive integer"
    if kind == "missing":
        field = _field_name(loc)
        return (field, "is required") if field else (None, "request body is required")
    return _field_name(loc), err.get("msg", "is invalid")


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(ApiError)
    async def handle_api_error(_: Request, exc: ApiError):
        return error_response(exc.status_code, exc.code, exc.message, exc.details)

    @app.exception_handler(RequestValidationError)
    async def handle_request_validation(_: Request, exc: RequestValidationError):
        details = []
        for err in exc.errors():
            field, message = _friendly(err)
            details.append({"field": field, "message": message} if field else {"message": message})
        text = "; ".join(f"{d['field']} {d['message']}" if "field" in d else d["message"] for d in details)
        return error_response(400, "VALIDATION_ERROR", f"Invalid request: {text}", details)

    @app.exception_handler(PoolTimeout)
    @app.exception_handler(OperationalError)
    async def handle_database_down(_: Request, __: Exception):
        return error_response(503, "SERVICE_UNAVAILABLE", "The database is unavailable. Try again shortly.")
