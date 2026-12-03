"""Server-side performance on localhost with a stub model (the Gemini call is not measured here)."""
import asyncio, base64, json, os, statistics, threading, time, platform
os.environ.setdefault("GOOGLE_API_KEY", "test-key-not-used")
import httpx, uvicorn
from pydantic_ai.models.function import FunctionModel
from pydantic_ai.messages import ModelResponse, ToolCallPart
from app import main
from test_api import ANSWER

DELAY = [0.0]
async def fn(messages, info):
    await asyncio.sleep(DELAY[0])
    return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, ANSWER)])
main.gemini._gemini = FunctionModel(fn)
PORT = 8765
server = uvicorn.Server(uvicorn.Config(main.app, port=PORT, log_level="error"))
threading.Thread(target=server.run, daemon=True).start()
while not server.started: time.sleep(0.05)
URL = f"http://127.0.0.1:{PORT}/estimate-macros"

def pct(v, q): v = sorted(v); return v[min(len(v) - 1, int(round(q * (len(v) - 1))))]

async def go():
    res = dict(machine=platform.platform(), python=platform.python_version(), sizes=[], concurrency=[])
    async with httpx.AsyncClient(timeout=120, limits=httpx.Limits(max_connections=200)) as c:
        for _ in range(20): await c.post(URL, json={"content": [{"text": "rice"}]})
        for label, kb in [("текст", 0), ("фото 100 КБ", 100), ("фото 1 МБ", 1024), ("фото 5 МБ", 5120)]:
            part = {"text": "rice"} if not kb else {"image_base64": base64.b64encode(os.urandom(kb * 1024)).decode(), "media_type": "image/jpeg"}
            t = []
            for _ in range(200):
                s = time.perf_counter(); r = await c.post(URL, json={"content": [part]}); t.append((time.perf_counter() - s) * 1000)
                assert r.status_code == 200
            res["sizes"].append(dict(label=label, n=len(t), median_ms=round(statistics.median(t), 1), p95_ms=round(pct(t, .95), 1)))
        DELAY[0] = 1.1
        for n in [1, 10, 50, 100]:
            async def one():
                s = time.perf_counter(); r = await c.post(URL, json={"content": [{"text": "rice"}]})
                return r.status_code, time.perf_counter() - s
            s = time.perf_counter(); out = await asyncio.gather(*[one() for _ in range(n)]); wall = time.perf_counter() - s
            res["concurrency"].append(dict(n=n, ok=sum(a == 200 for a, _ in out), wall_s=round(wall, 2),
                median_s=round(statistics.median(b for _, b in out), 2), max_s=round(max(b for _, b in out), 2), rps=round(n / wall, 1)))
    return res

res = asyncio.run(go()); server.should_exit = True
print(json.dumps(res, ensure_ascii=False, indent=1))
json.dump(res, open(os.path.join(os.path.dirname(__file__), "data/perf_results.json"), "w"), ensure_ascii=False, indent=1)
