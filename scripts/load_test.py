"""
Phase 4 load test — flood the gateway to trigger KEDA scale-up.
Usage: python scripts/load_test.py [--url URL] [--key KEY] [--workers N] [--requests N]
"""
import argparse
import asyncio
import time

import httpx


async def send_request(client: httpx.AsyncClient, url: str, key: str, i: int) -> float:
    start = time.perf_counter()
    try:
        r = await client.post(
            f"{url}/v1/chat/completions",
            headers={"Authorization": f"Bearer {key}"},
            json={
                "model": "qwen2.5:0.5b",
                "messages": [{"role": "user", "content": f"Say hello {i}"}],
            },
            timeout=300,
        )
        elapsed = time.perf_counter() - start
        print(f"[{i:03d}] status={r.status_code} elapsed={elapsed:.1f}s")
        return elapsed
    except Exception as exc:
        elapsed = time.perf_counter() - start
        print(f"[{i:03d}] ERROR {exc} elapsed={elapsed:.1f}s")
        return elapsed


async def run(url: str, key: str, workers: int, total: int) -> None:
    sem = asyncio.Semaphore(workers)
    async with httpx.AsyncClient() as client:
        async def bounded(i: int) -> float:
            async with sem:
                return await send_request(client, url, key, i)

        t0 = time.perf_counter()
        results = await asyncio.gather(*[bounded(i) for i in range(total)])
        total_time = time.perf_counter() - t0

    print(f"\n--- Results ---")
    print(f"Total requests : {total}")
    print(f"Concurrency    : {workers}")
    print(f"Total time     : {total_time:.1f}s")
    print(f"Avg latency    : {sum(results)/len(results):.1f}s")
    print(f"Min / Max      : {min(results):.1f}s / {max(results):.1f}s")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://ollama.localhost")
    parser.add_argument("--key", default="dev-key-1")
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--requests", type=int, default=20)
    args = parser.parse_args()

    asyncio.run(run(args.url, args.key, args.workers, args.requests))
