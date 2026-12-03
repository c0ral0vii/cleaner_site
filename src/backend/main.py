from __future__ import annotations

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from src.backend.v1 import contact_links, internal, orders, site_config
from src.config import settings


app = FastAPI(title="Cleaner Site API", version="1.0.0")
app.include_router(orders.router, prefix="/api/v1")
app.include_router(site_config.router, prefix="/api/v1")
app.include_router(internal.router, prefix="/api/v1")
app.include_router(contact_links.router, prefix="/api/v1")


@app.get("/api/v1/health", tags=["health"])
async def health() -> dict[str, str]:
    return {"status": "ok"}


settings.media_dir.mkdir(parents=True, exist_ok=True)
(settings.media_dir / "site").mkdir(parents=True, exist_ok=True)
app.mount(
    "/media/site", StaticFiles(directory=settings.media_dir / "site"), name="site-media"
)
app.mount(
    "/assets", StaticFiles(directory=settings.frontend_dir / "assets"), name="assets"
)
app.mount("/", StaticFiles(directory=settings.frontend_dir, html=True), name="frontend")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("src.backend.main:app", host="0.0.0.0", port=8000, reload=True)
