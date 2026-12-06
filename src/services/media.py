from __future__ import annotations

import asyncio
import io
import re
import uuid
from pathlib import Path

from fastapi import UploadFile
from PIL import Image, ImageOps, UnidentifiedImageError

from src.backend.dao import UnitOfWork
from src.config import settings
from src.db.models import OrderAttachment, SiteImage

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}
ALLOWED_VIDEO_TYPES = {"video/mp4"}
ALLOWED_UPLOAD_TYPES = ALLOWED_IMAGE_TYPES | ALLOWED_VIDEO_TYPES
CONTENT_EXTENSIONS = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "video/mp4": ".mp4",
}
RESPONSIVE_WIDTHS = {"mobile": 480, "tablet": 768, "desktop": 1200}
ORDER_IMAGE_MAX_SIDE = 1920
ORDER_IMAGE_QUALITY = 62
ORDER_PREPARED_IMAGE_MAX_BYTES = 2 * 1024 * 1024
CASE_IMAGE_KEY = re.compile(r"^case_(\d+)_(before|after)$")
CASE_CAPTION_LIMITS = {"caption_title": 120, "caption_text": 240}


class MediaValidationError(ValueError):
    pass


def _validate_image(data: bytes) -> None:
    try:
        with Image.open(io.BytesIO(data)) as image:
            image.verify()
    except (UnidentifiedImageError, OSError) as exc:
        raise MediaValidationError("Файл не является корректным изображением") from exc


def _validate_mp4(data: bytes) -> None:
    if len(data) < 12 or data[4:8] != b"ftyp":
        raise MediaValidationError("Файл не является корректным MP4-видео")


def _validate_media_sync(data: bytes, content_type: str) -> None:
    if content_type not in ALLOWED_UPLOAD_TYPES:
        raise MediaValidationError(
            f"Неподдерживаемый тип файла: {content_type or 'не указан'}"
        )
    if not data:
        raise MediaValidationError("Пустой файл")
    if len(data) > settings.max_upload_bytes:
        raise MediaValidationError("Файл превышает допустимый размер")
    if content_type in ALLOWED_IMAGE_TYPES:
        _validate_image(data)
    elif content_type == "video/mp4":
        _validate_mp4(data)


async def validate_media(data: bytes, content_type: str) -> None:
    await asyncio.to_thread(_validate_media_sync, data, content_type)


async def read_upload(upload: UploadFile) -> bytes:
    chunks: list[bytes] = []
    size = 0
    while chunk := await upload.read(1024 * 1024):
        size += len(chunk)
        if size > settings.max_upload_bytes:
            raise MediaValidationError("Файл превышает допустимый размер")
        chunks.append(chunk)
    return b"".join(chunks)


def _compress_order_image_sync(data: bytes) -> bytes:
    _validate_image(data)
    output = io.BytesIO()
    with Image.open(io.BytesIO(data)) as source:
        source = ImageOps.exif_transpose(source)
        if getattr(source, "is_animated", False):
            source.seek(0)
        source = source.convert("RGB")
        source.thumbnail(
            (ORDER_IMAGE_MAX_SIDE, ORDER_IMAGE_MAX_SIDE),
            Image.Resampling.LANCZOS,
        )
        source.save(
            output,
            "WEBP",
            quality=ORDER_IMAGE_QUALITY,
            method=6,
        )
    return output.getvalue()


def _is_prepared_order_image_sync(data: bytes, content_type: str) -> bool:
    if content_type != "image/webp" or len(data) > ORDER_PREPARED_IMAGE_MAX_BYTES:
        return False
    with Image.open(io.BytesIO(data)) as image:
        return (
            image.format == "WEBP"
            and not getattr(image, "is_animated", False)
            and max(image.size) <= ORDER_IMAGE_MAX_SIDE
            and image.getexif().get(274, 1) == 1
        )


async def save_order_upload(
    upload: UploadFile, order_id: int
) -> tuple[str, int, str, str]:
    content_type = (upload.content_type or "").lower()
    data = await read_upload(upload)
    await validate_media(data, content_type)

    if content_type in ALLOWED_IMAGE_TYPES:
        is_prepared = await asyncio.to_thread(
            _is_prepared_order_image_sync, data, content_type
        )
        if not is_prepared:
            data = await asyncio.to_thread(_compress_order_image_sync, data)
        extension = ".webp"
        stored_content_type = "image/webp"
    else:
        extension = CONTENT_EXTENSIONS[content_type]
        stored_content_type = content_type
    relative_path = Path("orders") / str(order_id) / f"{uuid.uuid4().hex}{extension}"
    absolute_path = settings.media_dir / relative_path
    await asyncio.to_thread(absolute_path.parent.mkdir, parents=True, exist_ok=True)
    await asyncio.to_thread(absolute_path.write_bytes, data)

    original_name = Path(upload.filename or f"upload{extension}").name[:255]
    return relative_path.as_posix(), len(data), original_name, stored_content_type


def _safe_key(key: str) -> str:
    safe = re.sub(r"[^a-z0-9_-]+", "-", key.lower()).strip("-")
    if not safe:
        raise MediaValidationError("Некорректный ключ изображения")
    return safe


def _save_responsive_sync(data: bytes, key: str) -> dict[str, str]:
    _validate_image(data)
    safe_key = _safe_key(key)
    output_dir = settings.media_dir / "site"
    output_dir.mkdir(parents=True, exist_ok=True)

    with Image.open(io.BytesIO(data)) as source:
        source = ImageOps.exif_transpose(source)
        if getattr(source, "is_animated", False):
            source.seek(0)
        source = source.convert("RGB")
        result: dict[str, str] = {}
        revision = uuid.uuid4().hex[:12]
        for variant, target_width in RESPONSIVE_WIDTHS.items():
            width = target_width
            height = max(1, round(source.height * width / source.width))
            resized = source.resize((width, height), Image.Resampling.LANCZOS)
            filename = f"{safe_key}-{revision}-{target_width}.webp"
            resized.save(output_dir / filename, "WEBP", quality=80, method=6)
            result[variant] = f"/media/site/{filename}"
    return result


async def save_responsive_image(data: bytes, key: str) -> dict[str, str]:
    if len(data) > settings.max_upload_bytes:
        raise MediaValidationError("Файл превышает допустимый размер")
    return await asyncio.to_thread(_save_responsive_sync, data, key)


def _save_site_video_sync(data: bytes, key: str) -> str:
    _validate_media_sync(data, "video/mp4")
    safe_key = _safe_key(key)
    output_dir = settings.media_dir / "site"
    output_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{safe_key}-{uuid.uuid4().hex[:12]}.mp4"
    (output_dir / filename).write_bytes(data)
    return f"/media/site/{filename}"


async def save_site_video(data: bytes, key: str) -> str:
    return await asyncio.to_thread(_save_site_video_sync, data, key)


def _resolve_local_media_sync(url: str) -> Path | None:
    if url.startswith("/media/"):
        root = settings.media_dir.resolve()
        candidate = root / url.removeprefix("/media/")
    elif url.startswith("/assets/"):
        root = (settings.frontend_dir / "assets").resolve()
        candidate = root / url.removeprefix("/assets/")
    else:
        return None
    candidate = candidate.resolve()
    if not candidate.is_relative_to(root):
        return None
    return candidate if candidate.is_file() else None


async def resolve_local_media(url: str) -> Path | None:
    return await asyncio.to_thread(_resolve_local_media_sync, url)


async def delete_media_files(paths: list[Path]) -> None:
    await asyncio.gather(
        *(asyncio.to_thread(path.unlink, missing_ok=True) for path in paths)
    )


def _existing_order_media_sync(
    attachments: list[OrderAttachment],
) -> list[tuple[OrderAttachment, Path]]:
    result: list[tuple[OrderAttachment, Path]] = []
    for attachment in attachments:
        path = settings.media_dir / attachment.storage_path
        if path.is_file():
            result.append((attachment, path))
    return result


async def get_existing_order_media(
    attachments: list[OrderAttachment],
) -> list[tuple[OrderAttachment, Path]]:
    return await asyncio.to_thread(_existing_order_media_sync, attachments)


async def get_site_images(group_name: str | None = None) -> list[SiteImage]:
    async with UnitOfWork() as unit_of_work:
        if group_name is None:
            return await unit_of_work.site_images.list_all()
        return await unit_of_work.site_images.list_by_group(group_name)


async def get_site_image(image_id: int) -> SiteImage | None:
    async with UnitOfWork() as unit_of_work:
        return await unit_of_work.site_images.get(image_id)


async def save_site_image_caption(
    *, image_id: int, field: str, raw_value: str, admin_id: int
) -> SiteImage:
    if field not in CASE_CAPTION_LIMITS:
        raise KeyError("Неизвестное поле подписи")
    value = " ".join(raw_value.split())
    if not value:
        raise ValueError("Текст не может быть пустым")
    if len(value) > CASE_CAPTION_LIMITS[field]:
        raise ValueError(
            f"Текст слишком длинный — максимум {CASE_CAPTION_LIMITS[field]} символов"
        )

    async with UnitOfWork() as unit_of_work:
        image = await unit_of_work.site_images.get(image_id)
        if image is None:
            raise LookupError("Слот изображения не найден")
        match = CASE_IMAGE_KEY.fullmatch(image.key)
        if match is None:
            raise ValueError("Подписи доступны только для фотографий «до/после»")

        pair_keys = (
            f"case_{match.group(1)}_before",
            f"case_{match.group(1)}_after",
        )
        pair = []
        for key in pair_keys:
            item = await unit_of_work.site_images.get_by_key(key)
            if item is not None:
                pair.append(item)

        before = {field: getattr(image, field)}
        for item in pair:
            unit_of_work.site_images.update_caption(item, field, value)
        unit_of_work.admin_audit_logs.create(
            admin_id=admin_id,
            action="site_image.caption.update",
            entity_type="site_image",
            entity_id=f"case_{match.group(1)}",
            before_data=before,
            after_data={field: value},
        )
        await unit_of_work.commit()
        return image


async def replace_site_image(
    *, image_id: int, data: bytes, admin_id: int
) -> tuple[str, list[Path]]:
    async with UnitOfWork() as unit_of_work:
        image = await unit_of_work.site_images.get(image_id)
        if image is None:
            raise LookupError("Слот изображения не найден")

        before = {
            "mobile_url": image.mobile_url,
            "tablet_url": image.tablet_url,
            "desktop_url": image.desktop_url,
        }
        variants = await save_responsive_image(data, image.key)
        unit_of_work.site_images.update_variants(image, variants)
        unit_of_work.admin_audit_logs.create(
            admin_id=admin_id,
            action="site_image.update",
            entity_type="site_image",
            entity_id=image.key,
            before_data=before,
            after_data=variants,
        )
        try:
            await unit_of_work.commit()
        except Exception:
            new_paths = [
                settings.media_dir / url.removeprefix("/media/")
                for url in variants.values()
            ]
            await delete_media_files(new_paths)
            raise

        old_paths: list[Path] = []
        for url in before.values():
            if url.startswith("/media/site/"):
                path = await resolve_local_media(url)
                if path is not None:
                    old_paths.append(path)
        return image.title, old_paths


async def replace_site_video(
    *, media_id: int, data: bytes, admin_id: int
) -> tuple[str, list[Path]]:
    async with UnitOfWork() as unit_of_work:
        video = await unit_of_work.site_images.get(media_id)
        if video is None or video.media_type != "video":
            raise LookupError("Слот видео не найден")

        before = {"url": video.desktop_url}
        url = await save_site_video(data, video.key)
        unit_of_work.site_images.update_video(video, url)
        unit_of_work.admin_audit_logs.create(
            admin_id=admin_id,
            action="site_video.update",
            entity_type="site_image",
            entity_id=video.key,
            before_data=before,
            after_data={"url": url},
        )
        try:
            await unit_of_work.commit()
        except Exception:
            await delete_media_files(
                [settings.media_dir / url.removeprefix("/media/")]
            )
            raise

        old_paths: list[Path] = []
        if before["url"].startswith("/media/site/"):
            old_path = await resolve_local_media(before["url"])
            if old_path is not None:
                old_paths.append(old_path)
        return video.title, old_paths
