import time
from functools import wraps
from typing import Callable, Any
from core.logger import get_logger

logger = get_logger(__name__)


class Metrics:
    _counters: dict[str, int] = {}
    _timers: dict[str, list[float]] = {}

    @classmethod
    def increment(cls, name: str) -> None:
        cls._counters[name] = cls._counters.get(name, 0) + 1

    @classmethod
    def record_time(cls, name: str, duration: float) -> None:
        if name not in cls._timers:
            cls._timers[name] = []
        cls._timers[name].append(duration)

    @classmethod
    def get_counter(cls, name: str) -> int:
        return cls._counters.get(name, 0)

    @classmethod
    def get_avg_time(cls, name: str) -> float:
        times = cls._timers.get(name, [])
        if not times:
            return 0.0
        return sum(times) / len(times)

    @classmethod
    def get_all(cls) -> dict:
        return {
            "counters": dict(cls._counters),
            "timers": {
                k: {
                    "avg": sum(v) / len(v) if v else 0,
                    "count": len(v),
                    "total": sum(v),
                }
                for k, v in cls._timers.items()
            },
        }

    @classmethod
    def reset(cls) -> None:
        cls._counters.clear()
        cls._timers.clear()


def timed(name: str) -> Callable:
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
            start = time.perf_counter()
            try:
                return await func(*args, **kwargs)
            finally:
                duration = time.perf_counter() - start
                Metrics.record_time(name, duration)
                Metrics.increment(f"{name}_calls")

        @wraps(func)
        def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
            start = time.perf_counter()
            try:
                return func(*args, **kwargs)
            finally:
                duration = time.perf_counter() - start
                Metrics.record_time(name, duration)
                Metrics.increment(f"{name}_calls")

        import asyncio

        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        return sync_wrapper

    return decorator
