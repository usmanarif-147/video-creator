"""
Redis Queue worker — listens for video generation jobs.
"""

import logging
from redis import Redis
from rq import Worker, Queue

from app.config import settings

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

logger = logging.getLogger(__name__)


def main():
    logger.info("Starting video creator worker...")
    redis_conn = Redis.from_url(settings.redis_url)
    queue = Queue(connection=redis_conn)
    worker = Worker([queue], connection=redis_conn)
    worker.work(with_scheduler=False)


if __name__ == "__main__":
    main()
