from app.models.notification import Notification
from app.models.user import User
from app.repositories.notification_repository import NotificationRepository
from app.schemas.notification import NotificationCreate


class NotificationService:
    def __init__(self, notifications: NotificationRepository) -> None:
        self.notifications = notifications  # dependency injection

    async def create(self, owner: User, data: NotificationCreate) -> Notification:
        # The owner comes from the token, never from the body: NotificationCreate has no owner_id.

        notification = Notification(owner_id=owner.id, **data.model_dump())
        return await self.notifications.add(notification)

        # data.model_dump() unpacks the four validated fields into the model's constructor,
        # like spreading an object in JavaScript.
        # It is safe only because extra="forbid" guarantees those four are all there is.
