import asyncio

import pytest

from resource_pool import AsyncResourcePool, PoolClosedError


@pytest.mark.asyncio
async def test_acquire_returns_resource() -> None:
    pool = AsyncResourcePool(["r1"])
    async with pool.acquire() as resource:
        assert resource == "r1"


@pytest.mark.asyncio
async def test_resource_returned_after_block() -> None:
    pool = AsyncResourcePool(["r1"])
    async with pool.acquire() as first:
        assert first == "r1"
    async with pool.acquire() as second:
        assert second == "r1"


@pytest.mark.asyncio
async def test_resource_returned_on_exception() -> None:
    pool = AsyncResourcePool(["r1"])
    with pytest.raises(ValueError):
        async with pool.acquire():
            raise ValueError("ошибка внутри блока")
    async with pool.acquire() as resource:
        assert resource == "r1"


@pytest.mark.asyncio
async def test_pool_limit_blocks_until_release() -> None:
    pool = AsyncResourcePool(["r1"])
    order: list[str] = []

    async def worker(name: str) -> None:
        async with pool.acquire():
            order.append(name)
            await asyncio.sleep(0.01)

    await asyncio.gather(worker("a"), worker("b"))
    assert order == ["a", "b"]


@pytest.mark.asyncio
async def test_concurrent_acquire_does_not_exceed_capacity() -> None:
    pool = AsyncResourcePool(["r1", "r2"])
    active = 0
    peak = 0

    async def worker() -> None:
        nonlocal active, peak
        async with pool.acquire():
            active += 1
            peak = max(peak, active)
            await asyncio.sleep(0.01)
            active -= 1

    await asyncio.gather(*(worker() for _ in range(10)))
    assert peak <= 2


@pytest.mark.asyncio
async def test_acquire_after_close_raises() -> None:
    pool = AsyncResourcePool(["r1"])
    await pool.close()
    with pytest.raises(PoolClosedError):
        async with pool.acquire():
            pass


@pytest.mark.asyncio
async def test_waiter_wakes_on_close() -> None:
    pool = AsyncResourcePool(["r1"])

    async def waiter() -> None:
        with pytest.raises(PoolClosedError):
            async with pool.acquire():
                pass

    async with pool.acquire():
        task = asyncio.create_task(waiter())
        await asyncio.sleep(0.01)
        await pool.close()
        await task
