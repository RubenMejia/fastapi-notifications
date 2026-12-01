from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.core.deps import CurrentUser
from app.db.session import DbSession
from app.repositories.notification_repository import NotificationRepository
from app.schemas.notification import NotificationCreate, NotificationResponse
from app.services.notification_service import NotificationService

router = APIRouter(prefix="/api/notifications", tags=["notifications"])


# Dependency injection function, like a constructor
def get_notification_service(db: DbSession) -> NotificationService:
    return NotificationService(NotificationRepository(db))


# Dependency injection for the notification service
NotificationServiceDependency = Annotated[NotificationService, Depends(get_notification_service)]


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    responses={status.HTTP_401_UNAUTHORIZED: {"description": "Missing, invalid or expired token"}},
)
async def create_notification(
    data: NotificationCreate,
    current_user: CurrentUser,
    service: NotificationServiceDependency,
) -> NotificationResponse:
    notification = await service.create(current_user, data)
    return NotificationResponse.model_validate(notification)
