"""Import every model here, so Alembic autogenerate can see it."""

from app.models.notification import Notification
from app.models.user import User

__all__ = ["User", "Notification"]
