import asyncio
import logging

from app.database.db import SessionLocal
from app.services.clean_quiz import cleanup_expired_quizzes


logger = logging.getLogger(__name__)


async def run_cleanup_job() -> int:
    async with SessionLocal() as db:
        deleted_count = await cleanup_expired_quizzes(db)
    return deleted_count


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    deleted_count = asyncio.run(run_cleanup_job())
    logger.info("Expired anonymous quizzes deleted: %s", deleted_count)


if __name__ == "__main__":
    main()
