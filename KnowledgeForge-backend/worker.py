import logging

from rq import Worker

from app.core.config import settings
from app.services.queue import get_queue, get_redis

logger = logging.getLogger(__name__)


if __name__ == "__main__":
    logger.info("Starting KnowledgeForge RQ worker", extra={"queue": settings.queue_name})
    Worker([get_queue()], connection=get_redis()).work()
