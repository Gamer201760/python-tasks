import asyncio
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager


class PoolClosedError(Exception):
    """Ошибка получения ресурса из закрытого пула"""


class AsyncResourcePool:
    def __init__(self, resources: list[object]) -> None:
        self._resources: list[object] = list(resources)
        self._condition = asyncio.Condition()
        self._closed = False

    @asynccontextmanager
    async def acquire(self) -> AsyncGenerator[object]:
        """Выдаёт ресурс и возвращает его в пул при выходе"""
        resource = await self._take()
        try:
            yield resource
        finally:
            await self._release(resource)

    async def close(self) -> None:
        """Закрывает пул и будит ожидающих"""
        async with self._condition:
            self._closed = True
            self._condition.notify_all()

    async def _take(self) -> object:
        async with self._condition:
            while True:
                if self._closed:
                    raise PoolClosedError("пул закрыт")
                if self._resources:
                    return self._resources.pop()
                await self._condition.wait()

    async def _release(self, resource: object) -> None:
        async with self._condition:
            self._resources.append(resource)
            self._condition.notify()
