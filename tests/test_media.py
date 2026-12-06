from __future__ import annotations

import io
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi import UploadFile
from PIL import Image
from starlette.datastructures import Headers

from src.db.models import SiteImage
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


async def test_upload_limit_is_applied_to_each_file_separately(
    monkeypatch,
) -> None:
    monkeypatch.setattr(
        media,
        "settings",
        replace(media.settings, max_upload_bytes=2),
    )
    first = UploadFile(file=io.BytesIO(b"ab"), filename="first.jpg")
    second = UploadFile(file=io.BytesIO(b"cd"), filename="second.jpg")
    oversized = UploadFile(file=io.BytesIO(b"abc"), filename="large.jpg")

    assert await media.read_upload(first) == b"ab"
    assert await media.read_upload(second) == b"cd"
    with pytest.raises(media.MediaValidationError, match="превышает"):
        await media.read_upload(oversized)


def test_order_photo_is_strongly_compressed() -> None:
    source = io.BytesIO()
    Image.effect_noise((3200, 2400), 80).convert("RGB").save(
        source,
        "JPEG",
        quality=95,
    )

    compressed = media._compress_order_image_sync(source.getvalue())

    assert len(compressed) < len(source.getvalue())
    with Image.open(io.BytesIO(compressed)) as image:
        assert image.format == "WEBP"
        assert max(image.size) == media.ORDER_IMAGE_MAX_SIDE


def test_prepared_order_webp_does_not_need_recompression() -> None:
    source = io.BytesIO()
    Image.new("RGB", (1600, 1200), "white").save(source, "WEBP", quality=62)

    assert media._is_prepared_order_image_sync(
        source.getvalue(), "image/webp"
    )


def test_large_order_webp_still_needs_recompression() -> None:
    source = io.BytesIO()
    Image.new("RGB", (2400, 1800), "white").save(source, "WEBP", quality=62)

    assert not media._is_prepared_order_image_sync(
        source.getvalue(), "image/webp"
    )


async def test_save_prepared_order_webp_without_recompression(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(media.asyncio, "to_thread", run_sync)
    monkeypatch.setattr(
        media,
        "settings",
        replace(media.settings, media_dir=tmp_path),
    )
    source = io.BytesIO()
    Image.new("RGB", (1600, 1200), "white").save(source, "WEBP", quality=62)
    prepared = source.getvalue()
    upload = UploadFile(
        file=io.BytesIO(prepared),
        filename="prepared.webp",
        headers=Headers({"content-type": "image/webp"}),
    )
    compress = MagicMock(side_effect=AssertionError("unexpected recompression"))
    monkeypatch.setattr(media, "_compress_order_image_sync", compress)

    storage_path, size, _, content_type = await media.save_order_upload(upload, 7)

    assert (tmp_path / storage_path).read_bytes() == prepared
    assert size == len(prepared)
    assert content_type == "image/webp"
    compress.assert_not_called()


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


def _site_image(image_id: int, key: str, title: str) -> SiteImage:
    return SiteImage(
        id=image_id,
        key=key,
        title=title,
        group_name="До и после",
        media_type="image",
        alt="",
        mobile_url=f"/media/site/{key}-480.webp",
        mobile_width=480,
        tablet_url=f"/media/site/{key}-768.webp",
        tablet_width=768,
        desktop_url=f"/media/site/{key}-1200.webp",
        desktop_width=1200,
        sort_order=image_id,
    )


async def test_replace_site_image_updates_only_selected_case_state(
    monkeypatch,
) -> None:
    before = _site_image(1, "case_1_before", "Работа 1: до")
    after = _site_image(2, "case_1_after", "Работа 1: после")
    images = {before.id: before, after.id: after}

    def update_variants(image, variants):
        image.mobile_url = variants["mobile"]
        image.tablet_url = variants["tablet"]
        image.desktop_url = variants["desktop"]
        return image

    site_images = SimpleNamespace(
        get=AsyncMock(side_effect=images.get),
        update_variants=MagicMock(side_effect=update_variants),
    )
    audit_logs = SimpleNamespace(create=MagicMock())
    unit_of_work = SimpleNamespace(
        site_images=site_images,
        admin_audit_logs=audit_logs,
        commit=AsyncMock(),
    )

    class FakeUnitOfWork:
        async def __aenter__(self):
            return unit_of_work

        async def __aexit__(self, exc_type, exc_value, traceback):
            return None

    variants = {
        "mobile": "/media/site/case_1_before-new-480.webp",
        "tablet": "/media/site/case_1_before-new-768.webp",
        "desktop": "/media/site/case_1_before-new-1200.webp",
    }
    monkeypatch.setattr(media, "UnitOfWork", FakeUnitOfWork)
    save_image = AsyncMock(return_value=variants)
    monkeypatch.setattr(media, "save_responsive_image", save_image)
    monkeypatch.setattr(media, "resolve_local_media", AsyncMock(return_value=None))

    title, old_paths = await media.replace_site_image(
        image_id=before.id, data=b"image", admin_id=42
    )

    assert title == "Работа 1: до"
    assert old_paths == []
    save_image.assert_awaited_once_with(b"image", "case_1_before")
    assert before.desktop_url == variants["desktop"]
    assert after.desktop_url == "/media/site/case_1_after-1200.webp"
    site_images.update_variants.assert_called_once_with(before, variants)
    unit_of_work.commit.assert_awaited_once()
    audit_logs.create.assert_called_once()


async def test_save_site_image_caption_updates_both_images_in_pair(
    monkeypatch,
) -> None:
    before = _site_image(1, "case_1_before", "Работа 1: до")
    after = _site_image(2, "case_1_after", "Работа 1: после")
    before.caption_title = after.caption_title = "Старый заголовок"
    before.caption_text = after.caption_text = "Старое описание"
    images = {before.id: before, after.id: after}
    images_by_key = {before.key: before, after.key: after}

    def update_caption(image, field, value):
        setattr(image, field, value)
        return image

    site_images = SimpleNamespace(
        get=AsyncMock(side_effect=images.get),
        get_by_key=AsyncMock(side_effect=images_by_key.get),
        update_caption=MagicMock(side_effect=update_caption),
    )
    audit_logs = SimpleNamespace(create=MagicMock())
    unit_of_work = SimpleNamespace(
        site_images=site_images,
        admin_audit_logs=audit_logs,
        commit=AsyncMock(),
    )

    class FakeUnitOfWork:
        async def __aenter__(self):
            return unit_of_work

        async def __aexit__(self, exc_type, exc_value, traceback):
            return None

    monkeypatch.setattr(media, "UnitOfWork", FakeUnitOfWork)

    result = await media.save_site_image_caption(
        image_id=after.id,
        field="caption_text",
        raw_value="  250 BYN   · диван 2,5 м  ",
        admin_id=42,
    )

    assert result is after
    assert before.caption_text == "250 BYN · диван 2,5 м"
    assert after.caption_text == "250 BYN · диван 2,5 м"
    assert site_images.update_caption.call_count == 2
    unit_of_work.commit.assert_awaited_once()
    audit_logs.create.assert_called_once()


async def test_replace_site_video_updates_video_slot(monkeypatch) -> None:
    video = SiteImage(
        id=10,
        key="hero_process_video",
        title="Видео процесса",
        group_name="Основные",
        media_type="video",
        alt="Процесс чистки",
        mobile_url="/assets/hero-process-540.mp4",
        mobile_width=0,
        tablet_url="/assets/hero-process-540.mp4",
        tablet_width=0,
        desktop_url="/assets/hero-process-540.mp4",
        desktop_width=0,
        sort_order=1,
    )

    def update_video(item, url):
        item.mobile_url = url
        item.tablet_url = url
        item.desktop_url = url

    site_images = SimpleNamespace(
        get=AsyncMock(return_value=video),
        update_video=MagicMock(side_effect=update_video),
    )
    unit_of_work = SimpleNamespace(
        site_images=site_images,
        admin_audit_logs=SimpleNamespace(create=MagicMock()),
        commit=AsyncMock(),
    )

    class FakeUnitOfWork:
        async def __aenter__(self):
            return unit_of_work

        async def __aexit__(self, exc_type, exc_value, traceback):
            return None

    monkeypatch.setattr(media, "UnitOfWork", FakeUnitOfWork)
    save_video = AsyncMock(
        return_value="/media/site/hero-process-video-new.mp4"
    )
    monkeypatch.setattr(media, "save_site_video", save_video)

    title, old_paths = await media.replace_site_video(
        media_id=video.id, data=b"video", admin_id=42
    )

    assert title == "Видео процесса"
    assert old_paths == []
    save_video.assert_awaited_once_with(b"video", "hero_process_video")
    assert video.desktop_url == "/media/site/hero-process-video-new.mp4"
    unit_of_work.commit.assert_awaited_once()
