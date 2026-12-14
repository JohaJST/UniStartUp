from django.apps import AppConfig
from django.db.backends.signals import connection_created


def _sqlite_unicode_lower(sender, connection, **kwargs):
    """
    У SQLite LOWER() и LIKE понимают регистр только для латиницы ASCII: «Ёлка» не находится по «ёлка».
    Подменяем LOWER() на питоновский (нужен только для разработки и тестов: в проде PostgreSQL).
    """
    if connection.vendor == "sqlite":
        connection.connection.create_function(
            "LOWER", 1, lambda s: s.lower() if isinstance(s, str) else s, deterministic=True
        )


class CoreConfig(AppConfig):
    name = 'core'

    def ready(self):
        connection_created.connect(_sqlite_unicode_lower)
