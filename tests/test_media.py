from __future__ import annotations

import io
from dataclasses import replace

from PIL import Image

from src.services import media


async def run_sync(func, /, *args, **kwargs):
    return func(*args, **kwargs)


async def test_save_responsive_image_runs_async_file_pipeline(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(media.asyncio, "to_thread", run_sync)
    monkeypatch.setattr(
        media,
        "settings",
        replace(media.settings, media_dir=tmp_path),
    )
    source = io.BytesIO()
    Image.new("RGB", (120, 60), "white").save(source, "PNG")

    variants = await media.save_responsive_image(source.getvalue(), "Hero image")

    assert set(variants) == {"mobile", "tablet", "desktop"}
    for variant, width in media.RESPONSIVE_WIDTHS.items():
        path = tmp_path / variants[variant].removeprefix("/media/")
        assert path.is_file()
        with Image.open(path) as image:
            assert image.width == width


async def test_resolve_local_media_rejects_path_traversal(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(media.asyncio, "to_thread", run_sync)
    media_dir = tmp_path / "media"
    media_dir.mkdir()
    outside = tmp_path / "secret.txt"
    outside.write_text("secret")
    monkeypatch.setattr(
        media,
        "settings",
        replace(media.settings, media_dir=media_dir),
    )

    assert await media.resolve_local_media("/media/../secret.txt") is None
