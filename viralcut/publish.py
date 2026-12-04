"""Публикация клипов на YouTube Shorts и TikTok (заглушка / stub).

YouTube: OAuth 2.0 через google-api-python-client (google-auth-oauthlib).
  * Если библиотеки не установлены — функция возвращает понятную инструкцию.
  * Настоящий upload требует installed-app credentials (client_id + client_secret)
    и refresh_token, полученный через OAuth consent screen.
  * Видео ≤ 60 с и aspect 9:16 / 4:5 / 1:1 автоматически помечаются как Shorts.

TikTok: публичного upload-API для сторонних клиентов НЕТ.
  * Официальный путь — TikTok Share Kit / Content Posting API (только для
    одобренных партнёров, требует review и business-заявку).
  * Для локального использования мы документируем curl-flow: пользователь
    вручную открывает браузер, получает access_token, а модуль формирует
    curl-команду для создания draft-клип (если токен с правами content_publish).
  * Никакие секреты не отправляются никуда, кроме официальных доменов TikTok.

Секреты хранятся в settings.json с правами 0600 (как ai_key).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import webbrowser
from pathlib import Path
from typing import Any, Dict, Optional

from .config import DATA_DIR
from . import settings as app_settings


# ---------------------------------------------------------------------------
# YouTube
# ---------------------------------------------------------------------------

def _yt_credentials_from_settings() -> Dict[str, str]:
    data = app_settings.get()
    return {
        "client_id": str(data.get("yt_client_id") or "").strip(),
        "client_secret": str(data.get("yt_client_secret") or "").strip(),
        "refresh_token": str(data.get("yt_refresh_token") or "").strip(),
    }


def yt_is_configured() -> bool:
    creds = _yt_credentials_from_settings()
    return bool(creds["client_id"] and creds["client_secret"])


def yt_oauth_authorize_url() -> str:
    creds = _yt_credentials_from_settings()
    if not creds["client_id"]:
        return "https://console.cloud.google.com/apis/credentials (client_id не задан)"
    from urllib.parse import urlencode

    params = {
        "client_id": creds["client_id"],
        "redirect_uri": "http://localhost:8765/oauth2callback",
        "response_type": "code",
        "scope": "https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.force-ssl",
        "access_type": "offline",
        "prompt": "consent",
    }
    return "https://accounts.google.com/o/oauth2/v2/auth?" + urlencode(params)


def yt_upload(
    file_path: str,
    title: str = "",
    description: str = "",
    privacy: str = "public",
    tags: Optional[list[str]] = None,
) -> Dict[str, Any]:
    """Загрузка MP4 на YouTube через google-api (OAuth).

    Возвращает dict с ключами:
      ok: bool
      video_id: str | None
      url: str | None
      error: str | None   — если библиотек нет, здесь инструкция по установке.
    """
    if not yt_is_configured():
        return {
            "ok": False,
            "video_id": None,
            "url": None,
            "error": "YouTube client_id/client_secret не заданы. "
                     "Задайте их через `krlzcut settings set --yt-client-id ...` "
                     "и `--yt-client-secret ...`, затем выполните OAuth.",
        }

    try:
        from google.auth.transport.requests import Request as _GRequest
        from google.oauth2.credentials import Credentials as _GCreds
        from googleapiclient.discovery import build as _gbuild
        from googleapiclient.http import MediaFileUpload as _GMedia
    except ImportError:
        return {
            "ok": False,
            "video_id": None,
            "url": None,
            "error": (
                "Не установлены google-api-python-client / google-auth-oauthlib.\n"
                "pip install google-api-python-client google-auth-oauthlib\n"
                "Затем задайте yt_client_id / yt_client_secret / yt_refresh_token "
                "и повторите."
            ),
        }

    creds_data = _yt_credentials_from_settings()
    if not creds_data["refresh_token"]:
        return {
            "ok": False,
            "video_id": None,
            "url": None,
            "error": (
                "Нет refresh_token. Откройте URL из `krlzcut publish youtube-auth-url`, "
                "получите code, обменяйте на токены и сохраните refresh_token через "
                "`krlzcut settings set --yt-refresh-token ...`."
            ),
        }

    try:
        credentials = _GCreds(
            None,
            refresh_token=creds_data["refresh_token"],
            client_id=creds_data["client_id"],
            client_secret=creds_data["client_secret"],
            token_uri="https://oauth2.googleapis.com/token",
        )
        if credentials.expired:
            credentials.refresh(_GRequest())

        youtube = _gbuild("youtube", "v3", credentials=credentials)
        body: Dict[str, Any] = {
            "snippet": {
                "title": title or "Short",
                "description": description or "",
                "tags": tags or [],
                "categoryId": "22",
            },
            "status": {"privacyStatus": privacy if privacy in ("public", "unlisted", "private") else "public"},
        }
        media = _GMedia(str(file_path), mimetype="video/mp4", resumable=True)
        request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
        response = request.execute()
        video_id = response.get("id")
        return {
            "ok": True,
            "video_id": video_id,
            "url": f"https://youtu.be/{video_id}" if video_id else None,
            "error": None,
        }
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "video_id": None, "url": None, "error": f"YouTube upload failed: {exc}"}


# ---------------------------------------------------------------------------
# TikTok (curl-flow documentation)
# ---------------------------------------------------------------------------

TT_UPLOAD_GUIDE = """
TikTok Content Posting API — официальный путь для сторонних загрузок.
Доступен ТОЛЬКО одобренным партнёрам (business review). Для локального
использования без партнёрского доступа НЕТ публичного upload-эндпоинта.

Что можно сделать сейчас (curl-flow, ручное подтверждение в браузере):

1. Создайте приложение на https://developers.tiktok.com/ (Client Key + Secret).
2. Откройте в браузере (замените CLIENT_KEY):
   https://www.tiktok.com/auth/authorize?client_key=CLIENT_KEY&scope=user.info.basic,video.upload&response_type=code&redirect_uri=http://localhost:8765/callback
3. После согласия TikTok редиректит на redirect_uri с ?code=...
4. Обменяйте code на access_token (curl):
   curl -X POST https://business-api.tiktok.com/open_api/v2.0/oauth/token/ \\
        -d "client_key=CLIENT_KEY&client_secret=CLIENT_SECRET&code=AUTH_CODE&grant_type=authorization_code"
5. Загрузите видео (если токен с правом video.upload):
   curl -X POST https://open-api.tiktok.com/video/upload/init/ \\
        -H "Access-Token: ACCESS_TOKEN" \\
        -d "upload_type=VIDEO_UPLOAD&region=US"
   → вернёт upload_url + video_id
6. Загрузите байты:
   curl -X PUT "$UPLOAD_URL" --data-binary @clip.mp4
7. Создайте пост (draft, требует content_publish scope):
   curl -X POST https://open-api.tiktok.com/video/post/ \\
        -H "Access-Token: ACCESS_TOKEN" \\
        -d "video_id=VIDEO_ID&title=CAPTION_TEXT"

Модуль НЕ отправляет секреты никуда, кроме официальных доменов TikTok.
"""


def tt_is_configured() -> bool:
    data = app_settings.get()
    return bool(str(data.get("tt_client_key") or "").strip() and str(data.get("tt_client_secret") or "").strip())


def tt_curl_flow(file_path: str, caption: str = "") -> Dict[str, Any]:
    """Возвращает готовые curl-команды для ручного выполнения пользователем."""
    data = app_settings.get()
    client_key = str(data.get("tt_client_key") or "").strip()
    if not client_key:
        return {
            "ok": False,
            "steps": [],
            "error": "tt_client_key не задан. Задайте через `krlzcut settings set --tt-client-key ...`.",
        }
    file_path = str(file_path)
    steps = [
        {
            "step": 1,
            "action": "open_browser",
            "url": f"https://www.tiktok.com/auth/authorize?client_key={client_key}&scope=user.info.basic,video.upload&response_type=code&redirect_uri=http://localhost:8765/callback",
            "note": "Получите code из redirect_uri после согласия.",
        },
        {
            "step": 2,
            "action": "curl",
            "command": (
                f'curl -X POST https://business-api.tiktok.com/open_api/v2.0/oauth/token/ '
                f'-d "client_key={client_key}&client_secret=<CLIENT_SECRET>&code=<AUTH_CODE>&grant_type=authorization_code"'
            ),
            "note": "Обменяйте code на access_token.",
        },
        {
            "step": 3,
            "action": "curl",
            "command": (
                f'curl -X POST https://open-api.tiktok.com/video/upload/init/ '
                f'-H "Access-Token: <ACCESS_TOKEN>" -d "upload_type=VIDEO_UPLOAD&region=US"'
            ),
            "note": "Получите upload_url и video_id.",
        },
        {
            "step": 4,
            "action": "curl",
            "command": f'curl -X PUT "$UPLOAD_URL" --data-binary @{file_path}',
            "note": "Загрузите байты MP4.",
        },
        {
            "step": 5,
            "action": "curl",
            "command": (
                f'curl -X POST https://open-api.tiktok.com/video/post/ '
                f'-H "Access-Token: <ACCESS_TOKEN>" '
                f'-d "video_id=<VIDEO_ID>&title={caption or "Short"}"'
            ),
            "note": "Создаёт draft-пост (требуется content_publish scope).",
        },
    ]
    return {"ok": True, "steps": steps, "error": None, "guide": TT_UPLOAD_GUIDE.strip()}


def tt_open_browser_auth() -> Dict[str, Any]:
    """Открывает браузер на странице авторизации TikTok (шаг 1 curl-flow)."""
    data = app_settings.get()
    client_key = str(data.get("tt_client_key") or "").strip()
    if not client_key:
        return {"ok": False, "error": "tt_client_key не задан."}
    url = (
        f"https://www.tiktok.com/auth/authorize?client_key={client_key}"
        f"&scope=user.info.basic,video.upload&response_type=code&redirect_uri=http://localhost:8765/callback"
    )
    try:
        webbrowser.open(url)
    except Exception:
        pass
    return {"ok": True, "url": url, "note": "Если браузер не открылся — скопируйте URL вручную."}


# ---------------------------------------------------------------------------
# Settings helpers (добавляются в settings.DEFAULTS через cli-патч)
# ---------------------------------------------------------------------------

PUBLISH_SETTINGS_KEYS = (
    "yt_client_id",
    "yt_client_secret",
    "yt_refresh_token",
    "tt_client_key",
    "tt_client_secret",
    "tt_access_token",
)


def get_publish_settings() -> Dict[str, Any]:
    data = app_settings.get()
    return {k: data.get(k, "") for k in PUBLISH_SETTINGS_KEYS}
