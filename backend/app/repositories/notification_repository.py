from sqlalchemy.ext.asyncio import AsyncSession

from app.models.notification import Notification


class NotificationRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def add(self, notification: Notification) -> Notification:
        self.db.add(notification)
        await self.db.commit()
        await self.db.refresh(notification)  # loads id, status, created_at, updated_at
        return notification

        # No IntegrityError handling this time: no unique column and foreing key cannot fail.
        # beacuse the owner comes from a user that get_current_user just loaded.
