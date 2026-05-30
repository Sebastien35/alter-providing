from src.infrastructure.config import Settings


class AuthService:
    def __init__(self, settings: Settings) -> None:
        self._keys: set[str] = set(settings.api_keys)

    def is_valid(self, key: str) -> bool:
        return key in self._keys
