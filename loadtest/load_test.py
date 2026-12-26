import concurrent.futures
import json
import random
import time
import urllib.request

URL = "http://localhost:8080/predict"
DURATION_SEC = 60
WORKERS = 16


def worker(end_time: float) -> tuple[int, int]:
    ok, err = 0, 0
    while time.time() < end_time:
        payload = json.dumps({
            "features": [round(random.uniform(-2.0, 2.0), 3) for _ in range(6)]
        }).encode("utf-8")
        req = urllib.request.Request(
            URL, data=payload, headers={"Content-Type": "application/json"}
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                if resp.status == 200:
                    ok += 1
                else:
                    err += 1
        except Exception:
            err += 1
    return ok, err


if __name__ == "__main__":
    print(f"Sending load to {URL} with {WORKERS} workers for {DURATION_SEC}s...")
    end = time.time() + DURATION_SEC
    with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as ex:
        results = list(ex.map(worker, [end] * WORKERS))
    total_ok = sum(r[0] for r in results)
    total_err = sum(r[1] for r in results)
    print(f"Done -> 200 OK: {total_ok} | Errors: {total_err} | RPS: {total_ok / DURATION_SEC:.1f}")
