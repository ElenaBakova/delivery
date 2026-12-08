from dataclasses import dataclass
from typing import final

from libs.errs.validate_required import validate_required


@final
@dataclass(frozen=True)
class CreateCourierCommand:
    name: str

    def __post_init__(self) -> None:
        validate_required(self.name, str, "name")
