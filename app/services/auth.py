from typing import Optional
import uuid

from fastapi import Request


async def get_current_user_optional(_request: Request) -> Optional[uuid.UUID]:
    """
    Auth stub: returns None until real authentication is implemented.
    Replace with token/session validation later.
    """
    return None
