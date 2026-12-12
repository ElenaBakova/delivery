from fastapi import HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from .adapters.input.http.openapi.model.error import Error


class GlobalExceptionHandler:
    async def handle(self, _request: Request, exception: Exception) -> JSONResponse:
        headers = None
        if isinstance(exception, HTTPException):
            code = exception.status_code
            message = str(exception.detail)
            headers = exception.headers
        elif isinstance(exception, RequestValidationError):
            code = status.HTTP_400_BAD_REQUEST
            message = "; ".join(
                f"{'.'.join(map(str, error['loc']))}: {error['msg']}"
                for error in exception.errors()
            )
        else:
            code = status.HTTP_500_INTERNAL_SERVER_ERROR
            message = "Internal server error"

        return JSONResponse(
            Error(code=code, message=message).model_dump(), status_code=code, headers=headers
        )
