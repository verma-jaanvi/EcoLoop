from __future__ import annotations

from typing import Any


class RedisTaskConsumer:
    def __init__(self, redis_client: Any, stream_name: str, group_name: str, consumer_name: str) -> None:
        self.redis_client = redis_client
        self.stream_name = stream_name
        self.group_name = group_name
        self.consumer_name = consumer_name

    async def start(self) -> None:
        pass

    async def stop(self) -> None:
        pass

    async def _process_message(self, message: dict) -> None:
        pass
