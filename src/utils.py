class Clamped:
    """Keeps an attribute between -limit and limit."""

    def __init__(self, limit: float, default: float = 0):
        self.limit = limit
        self.default = default

    def __set_name__(self, owner: type, name: str) -> None:
        self.store = "_" + name

    def __get__(self, obj: object, owner: type | None = None) -> float:
        return getattr(obj, self.store, self.default)

    def __set__(self, obj: object, value: float) -> None:
        setattr(obj, self.store, max(-self.limit, min(self.limit, value)))
