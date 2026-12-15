"""Haeron alohida sayti. O'z manzilida turadi, hamma ma'lumotni botdan oladi (baza bitta).
Railway Variables: BOT_URL=https://botingiz-manzili   PROXY_KEY=uzun-maxfiy-soz"""
import os
from aiohttp import web, ClientSession, ClientTimeout

BOT = os.environ["BOT_URL"].rstrip("/")
KEY = os.environ.get("PROXY_KEY", "")
SKIP = {"host", "connection", "content-length", "content-encoding", "transfer-encoding", "accept-encoding", "keep-alive"}

async def session(app):
    async with ClientSession(timeout=ClientTimeout(total=60), cookie_jar=__import__("aiohttp").DummyCookieJar()) as s:
        app["s"] = s
        yield

async def forward(r):
    path = "/sayt" if r.path == "/" else r.raw_path
    h = {k: v for k, v in r.headers.items() if k.lower() not in SKIP}
    h["X-Proxy-Key"] = KEY
    h["X-Client-IP"] = r.headers.get("X-Forwarded-For", r.remote or "").split(",")[-1].strip()
    body = await r.read()
    async with r.app["s"].request(r.method, BOT + path, headers=h, data=body or None, allow_redirects=False) as x:
        res = web.Response(status=x.status, body=await x.read())
        res.headers.popall("Content-Type", None)
        for k, v in x.headers.items():
            if k.lower() not in SKIP: res.headers.add(k, v)
        return res

app = web.Application(client_max_size=25 * 1024 * 1024)
app.cleanup_ctx.append(session)
app.router.add_route("*", "/{tail:.*}", forward)

if __name__ == "__main__":
    web.run_app(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
