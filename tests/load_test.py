import argparse
import asyncio
import math
import statistics
import time

import httpx


async def measure_endpoint(url, request_count, concurrency):
    semaphore = asyncio.Semaphore(concurrency)
    latencies = []
    statuses = []
    errors = []
    limits = httpx.Limits(max_connections=concurrency)

    async with httpx.AsyncClient(timeout=10, limits=limits) as client:
        async def send_request():
            async with semaphore:
                started = time.perf_counter()
                try:
                    response = await client.get(url)
                    statuses.append(response.status_code)
                except httpx.HTTPError as error:
                    errors.append(type(error).__name__)
                finally:
                    latencies.append(time.perf_counter() - started)

        started = time.perf_counter()
        await asyncio.gather(*(send_request() for _ in range(request_count)))
        elapsed = time.perf_counter() - started

    ordered = sorted(latencies)
    p95_index = max(0, math.ceil(len(ordered) * 0.95) - 1)
    return {
        "requests": request_count,
        "responses": len(statuses),
        "errors": len(errors),
        "non_200": sum(status != 200 for status in statuses),
        "rps": request_count / elapsed if elapsed else 0,
        "p50_ms": statistics.median(ordered) * 1000 if ordered else 0,
        "p95_ms": ordered[p95_index] * 1000 if ordered else 0,
        "max_ms": max(ordered) * 1000 if ordered else 0,
        "error_types": sorted(set(errors)),
    }


async def main(args):
    endpoints = {
        "backend /health": f"{args.backend.rstrip('/')}/health",
        "frontend /": args.frontend.rstrip("/"),
    }
    failed = False

    for label, url in endpoints.items():
        result = await measure_endpoint(url, args.requests, args.concurrency)
        print(
            f"{label}: requests={result['requests']} responses={result['responses']} "
            f"errors={result['errors']} non_200={result['non_200']} "
            f"rps={result['rps']:.1f} p50={result['p50_ms']:.1f}ms "
            f"p95={result['p95_ms']:.1f}ms max={result['max_ms']:.1f}ms "
            f"error_types={result['error_types']}"
        )
        failed |= result["errors"] > 0 or result["non_200"] > 0

    return 1 if failed else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Lightweight local HTTP load test")
    parser.add_argument("--backend", default="http://127.0.0.1:8000")
    parser.add_argument("--frontend", default="http://127.0.0.1:3000")
    parser.add_argument("--requests", type=int, default=200)
    parser.add_argument("--concurrency", type=int, default=20)
    options = parser.parse_args()
    raise SystemExit(asyncio.run(main(options)))