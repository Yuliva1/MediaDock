"""X (Twitter) gönderilerindeki fotoğrafları çözer.

yt-dlp X'te yalnızca videoları döndürür; fotoğraflı tweet'lerde "No video could
be found" der, karışık tweet'lerde fotoğrafları atlar. Oysa aynı istekte aldığı
gönderi verisinde fotoğraflar da vardır. Burada o veri doğrudan okunur; ayrı bir
adrese istek atılmaz. (v1.2.1'e kadar kullanılan "syndication" adresini X kapattı.)

Fotoğraf adresleri (``pbs.twimg.com/media/...``) kalıcıdır, süresi dolmaz.
"""

from __future__ import annotations

import html
import re
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlparse

_STATUS_RE = re.compile(r"/(?:i/web/)?(?:[^/]+/)?status(?:es)?/(\d+)")
X_HOSTS = ("x.com", "twitter.com", "mobile.twitter.com", "mobile.x.com", "fxtwitter.com", "vxtwitter.com")


@dataclass
class XMedia:
    kind: str  # "image" | "video"
    url: str  # görsel için doğrudan adres, video için tweet adresi
    thumbnail_url: str
    width: int = 0
    height: int = 0
    video_index: int = 0  # yt-dlp oynatma listesindeki video sırası (yalnızca video)


@dataclass
class XPost:
    tweet_id: str
    text: str
    author: str
    media: list[XMedia]

    @property
    def has_photos(self) -> bool:
        return any(m.kind == "image" for m in self.media)


def tweet_id_from_url(url: str) -> str | None:
    try:
        p = urlparse(url)
    except ValueError:
        return None
    host = (p.hostname or "").lower()
    if not any(host == h or host.endswith("." + h) for h in X_HOSTS):
        return None
    m = _STATUS_RE.search(p.path)
    return m.group(1) if m else None


def _orig(url: str) -> str:
    # pbs.twimg.com/media/ABC.jpg -> en yüksek kalite
    if "pbs.twimg.com/media/" in url and "name=" not in url:
        return url + ("&" if "?" in url else "?") + "name=orig"
    return url


def post_from_status(url: str, tweet_id: str, status: dict[str, Any]) -> XPost:
    """yt-dlp'nin çözdüğü gönderi verisini fotoğraf/video listesine çevirir."""
    details: list[dict[str, Any]] = []
    # Sıra yt-dlp'nin oynatma listesiyle aynı olmalı (video_index buna dayanır).
    for source in (status, status.get("quoted_status") or {}):
        details += (source.get("extended_entities") or {}).get("media") or []

    media: list[XMedia] = []
    video_no = 0
    for d in details:
        kind = str(d.get("type") or "")
        size = d.get("original_info") or {}
        w, h = int(size.get("width") or 0), int(size.get("height") or 0)
        thumb = str(d.get("media_url_https") or "")
        if kind == "photo":
            if thumb:
                media.append(XMedia("image", _orig(thumb), thumb, w, h))
        elif kind in ("video", "animated_gif"):
            video_no += 1
            media.append(XMedia("video", url, thumb, w, h, video_index=video_no))

    user = status.get("user") or {}
    author = str(user.get("screen_name") or user.get("name") or "")
    raw_text = html.unescape(str(status.get("full_text") or status.get("text") or ""))
    text = re.sub(r"\s*https://t\.co/\S+\s*$", "", raw_text).strip()
    return XPost(tweet_id=tweet_id, text=text, author=author, media=media)


def fetch_post(url: str) -> XPost | None:
    tweet_id = tweet_id_from_url(url)
    if not tweet_id:
        return None
    from core.extractor import fetch_x_status

    status = fetch_x_status(tweet_id)
    return post_from_status(url, tweet_id, status) if status else None
