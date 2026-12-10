def validate_required(value: object, expected_type: type[object], name: str) -> None:
    if not isinstance(value, expected_type):
        raise TypeError(f"{name} must be of type {expected_type.__name__}")
    if value is None:
        raise ValueError(f"{name} can't be None")
