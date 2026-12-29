"""Контракты внешних служб. Для практики их заменяют тестовыми объектами."""


class DatabaseConnector:
    def fetch_user(self, user_id: int) -> dict:
        raise NotImplementedError


class UserAPI:
    def get_user(self, user_id: int) -> dict | None:
        raise NotImplementedError
