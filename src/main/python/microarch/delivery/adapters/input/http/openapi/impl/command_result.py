from typing import TypeVar

from fastapi import HTTPException, status
from libs.errs import Error, Result

T = TypeVar("T")


def check_result(result: Result[T, Error]) -> T:
    if result.is_failure:
        raise HTTPException(status.HTTP_409_CONFLICT, detail=result.error.message)
    return result.value
