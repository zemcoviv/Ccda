from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from app.routers import dashboard, schemes, kill_chain, indicators, incidents, sources
from app.connectors import start_background_fetchers
from app.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    await start_background_fetchers(settings.db_path)
    yield


app = FastAPI(title="CyberCrime Analytics API", version="1.0.0", lifespan=lifespan)

app.include_router(dashboard.router)
app.include_router(schemes.router)
app.include_router(kill_chain.router)
app.include_router(indicators.router)
app.include_router(incidents.router)
app.include_router(sources.router)


@app.get("/api/health")
async def health():
    import aiosqlite
    try:
        async with aiosqlite.connect(settings.db_path) as db:
            async with db.execute("SELECT COUNT(*) FROM incidents") as cur:
                count = (await cur.fetchone())[0]
        db_ok = True
    except Exception:
        count = 0
        db_ok = False
    return JSONResponse({"status": "ok", "db_ok": db_ok, "incident_count": count})


app.mount("/css", StaticFiles(directory="static/css"), name="css")
app.mount("/js", StaticFiles(directory="static/js"), name="js")


@app.get("/{full_path:path}")
async def serve_spa(full_path: str):
    return FileResponse("static/index.html")
