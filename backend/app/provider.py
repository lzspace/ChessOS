"""Read-only Chess.com adapter. The caller owns retry scheduling and serialization."""
import os
import re
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

import httpx


class ProviderError(Exception):
    def __init__(self, code, message, retryable=False, retry_after=0):
        self.code, self.message = code, message
        self.retryable, self.retry_after = retryable, retry_after
        super().__init__(message)


class ChessCom:
    def __init__(self, client=None):
        self.client = client or httpx.Client(
            timeout=httpx.Timeout(15, connect=5), follow_redirects=False,
            headers={"User-Agent": os.getenv("CHESSCOM_USER_AGENT", "PersonalChessTrainer/0.1 (local personal use)")},
        )

    def close(self):
        self.client.close()

    def get(self, path, headers=None):
        if not re.fullmatch(r"/player/[a-z0-9_-]{2,25}(?:/games/(?:archives|\d{4}/(?:0[1-9]|1[0-2])))?", path):
            raise ProviderError("invalid_archive", "Ungültiger Archivpfad.")
        try:
            response = self.client.get("https://api.chess.com/pub" + path, headers=headers or {})
        except httpx.RequestError:
            raise ProviderError("provider_unavailable", "Chess.com ist vorübergehend nicht erreichbar.", True) from None
        if response.status_code == 404:
            raise ProviderError("profile_not_found", "Das öffentliche Chess.com-Profil oder Archiv wurde nicht gefunden (404).")
        if response.status_code == 429 or response.status_code >= 500:
            retry = response.headers.get("Retry-After", "0")
            try:
                seconds = float(retry)
            except ValueError:
                try:
                    seconds = (parsedate_to_datetime(retry) - datetime.now(timezone.utc)).total_seconds()
                except (ValueError, TypeError):
                    seconds = 0
            code = "rate_limited" if response.status_code == 429 else "provider_unavailable"
            message = "Chess.com begrenzt die Anfragen (429)." if response.status_code == 429 else "Chess.com ist vorübergehend nicht verfügbar."
            raise ProviderError(code, message, True, max(0, min(seconds, 3600)))
        if response.status_code not in (200, 304):
            raise ProviderError("provider_rejected", f"Chess.com hat die Anfrage abgelehnt ({response.status_code}).")
        if response.status_code == 304:
            return None, response.headers
        try:
            data = response.json()
            if not isinstance(data, dict):
                raise ValueError()
        except ValueError:
            raise ProviderError("invalid_response", "Chess.com hat eine ungültige Antwort geliefert.", True) from None
        return data, response.headers
