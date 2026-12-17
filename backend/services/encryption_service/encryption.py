import base64
import hashlib
import os
from cryptography.fernet import Fernet, InvalidToken


class DataEncryptionService:
    """
    Сервис шифрования персональных данных (152-ФЗ) при хранении в БД (Encryption at Rest).
    Использует Fernet (AES + HMAC-SHA256 для проверки целостности).
    """

    def __init__(self) -> None:
        # В продакшене ключ берётся из переменной окружения или Vault вуза
        raw_secret = os.getenv("ENCRYPTION_SECRET_KEY", "mirea-sdo-events-secret-key-2026")
        # Приводим любой секрет к строгому 32-байтовому ключу в формате URL-safe base64
        digest = hashlib.sha256(raw_secret.encode("utf-8")).digest()
        fernet_key = base64.urlsafe_b64encode(digest)
        self._cipher = Fernet(fernet_key)

    def encrypt(self, value: str | None) -> str | None:
        """Шифрует строку перед записью в базу данных."""
        if not value:
            return value
        clean = str(value).strip()
        # Защита от двойного шифрования, если строка уже зашифрована
        if clean.startswith("enc::"):
            return clean
        token = self._cipher.encrypt(clean.encode("utf-8")).decode("utf-8")
        return f"enc::{token}"

    def decrypt(self, value: str | None) -> str | None:
        """Расшифровывает строку при чтении из базы данных (для CSV и кабинета организатора)."""
        if not value:
            return value
        clean = str(value)
        if not clean.startswith("enc::"):
            # Если в БД лежат старые незашифрованные тестовые данные — возвращаем как есть
            return clean
        token = clean[5:].encode("utf-8")
        try:
            return self._cipher.decrypt(token).decode("utf-8")
        except InvalidToken:
            return "[Ошибка расшифровки]"


# Единый экземпляр сервиса для импорта в репозитории и роутерах
crypto_service = DataEncryptionService()
