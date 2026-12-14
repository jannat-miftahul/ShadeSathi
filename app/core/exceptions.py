from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class NotFound(Exception):
    pass


class Conflict(Exception):
    pass


class Unauthorized(Exception):
    pass


class Forbidden(Exception):
    pass


def register_exception_handlers(app: FastAPI) -> None:
    mapping = {NotFound: 404, Conflict: 409, Unauthorized: 401, Forbidden: 403}

    async def domain_error(_: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(status_code=mapping[type(exc)], content={"detail": str(exc)})

    for error_type in mapping:
        app.add_exception_handler(error_type, domain_error)

    @app.exception_handler(Exception)
    async def unexpected_error(_: Request, __: Exception) -> JSONResponse:
        return JSONResponse(status_code=500, content={"detail": "An unexpected server error occurred."})
