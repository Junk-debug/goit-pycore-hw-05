from typing import Callable


def caching_fibonacci() -> Callable:
    cache = {0: 0, 1: 1}

    def fibonacci(n: int) -> int:
        if n < 0:
            return 0
        if n in cache:
            return cache[n]
        cache[n] = fibonacci(n - 1) + fibonacci(n - 2)
        return cache[n]

    return fibonacci


def fibonacci_dp(n: int) -> int:
    prev, curr = 0, 1
    for _ in range(n):
        prev, curr = curr, prev + curr
    return prev
