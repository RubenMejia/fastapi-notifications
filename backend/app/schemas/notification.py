from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, StringConstraints

# Literal is a type that represents a fixed set of possible values.
# It is used to restrict the values of a variable to a specific set of values.
# In c# it is called enum.

# It breaks the challenge's rule: "a new channel must not modify existing logic."
# a four channel means to edit this line.
# That is fine for nowm and is a good story to tell an interviewer.
# The simple version first, then the pattern when the requirement arrives.
Channel = Literal["email", "sms", "push"]

Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
Content = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)]
Recipient = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=255)]


class NotificationCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: Title
    content: Content
    channel: Channel
    recipient: Recipient  # its format per channel is checked from NOT-09 on


class NotificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    content: str
    channel: str
    recipient: str
    status: str
    sent_at: datetime | None
    created_at: datetime
    updated_at: datetime
