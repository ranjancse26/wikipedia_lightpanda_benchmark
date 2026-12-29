#!/usr/bin/env python3
"""Benchmark 100 Wikipedia pages through hosted Lightpanda + a Kasaro proxy.

The browser observes page traffic through CDP.  CDP byte counts are useful
estimates, but they are not the same as Kasaro's upstream/TLS byte counters.
Use --report-only with a Kasaro usage export to reconcile the run total later.
"""
from __future__ import annotations

import argparse
import asyncio
import csv
import json
import logging
import math
import os
import re
import sys
import time
import traceback
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # Environment variables still work without python-dotenv.
    pass

from playwright.async_api import async_playwright


DECIMAL_GB = 1_000_000_000
DEFAULT_KASARO_PRICE = 0.30
DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)
SENSITIVE_QUERY_KEYS = {
    "access_token",
    "api_key",
    "apikey",
    "auth",
    "authorization",
    "key",
    "password",
    "secret",
    "session",
    "sessionid",
    "sig",
    "signature",
    "token",
}
REQUEST_CSV_FIELDS = [
    "page",
    "page_url",
    "request",
    "hop",
    "request_id",
    "method",
    "url",
    "resource_type",
    "status",
    "start_time",
    "end_time",
    "duration_seconds",
    "upload_bytes",
    "upload_header_bytes_estimate",
    "upload_body_bytes",
    "download_bytes",
    "download_header_bytes_estimate",
    "download_body_bytes_estimate",
    "total_bytes",
    "estimated_cost_usd",
    "upload_bytes_basis",
    "download_bytes_basis",
    "from_cache",
    "cache_hit",
    "failed",
    "incomplete",
    "error",
]


class ConfigurationError(RuntimeError):
    pass


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def as_int(value: Any, default: int | None = None) -> int | None:
    try:
        return int(value) if value is not None else default
    except (TypeError, ValueError):
        return default


def as_float(value: Any) -> float | None:
    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None


def sanitize_text(value: Any) -> str:
    """Remove credentials that could appear in an exception or endpoint URL."""
    text = str(value)
    for name in (
        "LPD_TOKEN", "LIGHTPANDA_API_TOKEN", "LIGHTPANDA_CDP_WS_URL",
        "KASARO_PROXY_KEY", "KASARO_PROXY_URL",
    ):
        secret = os.getenv(name, "").strip()
        if secret:
            text = text.replace(secret, "[REDACTED]")
    return re.sub(r"(?i)(token=)[^&\s]+", r"\1[REDACTED]", text)


def redact_url(value: str) -> str:
    """Keep URLs useful in reports without retaining credentials or userinfo."""
    try:
        parts = urlsplit(value)
        if not parts.scheme or not parts.netloc:
            return value
        netloc = parts.netloc.rsplit("@", 1)[-1]
        query = [
            (key, "[REDACTED]" if key.lower() in SENSITIVE_QUERY_KEYS else val)
            for key, val in parse_qsl(parts.query, keep_blank_values=True)
        ]
        return urlunsplit((parts.scheme, netloc, parts.path, urlencode(query), parts.fragment))
    except Exception:
        return "[INVALID_URL]"


def cost_for_bytes(byte_count: int, price_usd_per_gb: float) -> float:
    # Keep JSON reports readable while retaining sub-microcent precision.
    return round(byte_count / DECIMAL_GB * price_usd_per_gb, 12)


def format_usd(value: float | None, digits: int = 10) -> str:
    return "n/a" if value is None else f"${value:.{digits}f}"


def header_items(headers: dict[str, Any] | None):
    if not headers:
        return
    for key, value in headers.items():
        # HTTP/2 pseudo-headers are represented by the request line instead.
        if str(key).startswith(":"):
            continue
        values = value if isinstance(value, (list, tuple)) else [value]
        for item in values:
            if item is not None:
                yield str(key), str(item)


def request_line_bytes(method: str, url: str) -> int:
    parts = urlsplit(url)
    target = parts.path or "/"
    if parts.query:
        target += "?" + parts.query
    return len(f"{method} {target} HTTP/1.1\r\n".encode("utf-8"))


def headers_bytes(headers: dict[str, Any] | None) -> int:
    return sum(
        len(f"{key}: {value}\r\n".encode("utf-8"))
        for key, value in header_items(headers)
    )


def response_header_estimate(record: "RequestRecord") -> int:
    if not record.status and not record.response_headers and not record.extra_response_headers:
        return 0
    status = record.status or 0
    reason = f" {record.status_text}" if record.status_text else ""
    first_line = f"HTTP/1.1 {status}{reason}\r\n"
    headers = record.extra_response_headers or record.response_headers
    return len(first_line.encode("utf-8")) + headers_bytes(headers) + 2


@dataclass
class ConnectionConfig:
    endpoint: str

    @property
    def safe_endpoint(self) -> str:
        return redact_url(self.endpoint)

    @property
    def proxy_id(self) -> str:
        parts = urlsplit(self.endpoint)
        return parts.hostname or parts.netloc or ""


def build_connection_config() -> ConnectionConfig:
    endpoint = os.getenv("LIGHTPANDA_CDP_WS_URL", "").strip()
    if not endpoint:
        raise ConfigurationError(
            "Set LIGHTPANDA_CDP_WS_URL to the Lightpanda CDP WebSocket URL "
        )
    parts = urlsplit(endpoint)
    if parts.scheme not in {"ws", "wss"} or not parts.netloc:
        raise ConfigurationError("LIGHTPANDA_CDP_WS_URL must be an absolute ws:// or wss:// URL.")

    query = dict(parse_qsl(parts.query, keep_blank_values=True))
    query["browser"] = "lightpanda"

    return ConnectionConfig(endpoint)


def load_urls(path: Path, expected_count: int, allow_other_count: bool) -> list[str]:
    urls: list[str] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        value = line.strip()
        if not value or value.startswith("#"):
            continue
        parts = urlsplit(value)
        hostname = (parts.hostname or "").lower()
        is_wikipedia = hostname == "wikipedia.org" or hostname.endswith(".wikipedia.org")
        if parts.scheme not in {"http", "https"} or not parts.netloc or not is_wikipedia:
            raise ValueError(f"{path}:{line_number}: expected an absolute Wikipedia HTTP(S) URL")
        if parts.username or parts.password:
            raise ValueError(f"{path}:{line_number}: URL userinfo is not allowed")
        urls.append(value)
    if not urls:
        raise ValueError(f"No URLs found in {path}")
    if len(urls) != expected_count and not allow_other_count:
        raise ValueError(
            f"Expected {expected_count} Wikipedia URLs in {path}, found {len(urls)}. "
            "Edit the file or use --allow-other-count for a smoke test."
        )
    return urls


class RunLogger:
    """Mirror human-readable logs to console/run.log and write requests.jsonl."""

    def __init__(self, run_dir: Path):
        self.run_dir = run_dir
        run_dir.mkdir(parents=True, exist_ok=True)
        self.requests_path = run_dir / "requests.jsonl"
        self.requests_path.write_text("", encoding="utf-8")
        self.logger = logging.getLogger(f"wikipedia_benchmark.{id(self)}")
        self.logger.setLevel(logging.DEBUG)
        self.logger.propagate = False
        formatter = logging.Formatter(
            "%(asctime)s %(levelname)s %(message)s", datefmt="%Y-%m-%dT%H:%M:%S%z"
        )
        file_handler = logging.FileHandler(run_dir / "run.log", encoding="utf-8")
        file_handler.setFormatter(formatter)
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)

    def log(self, level: int, message: str, *args: Any, **kwargs: Any) -> None:
        rendered = message % args if args else message
        self.logger.log(level, sanitize_text(rendered), **kwargs)

    def info(self, message: str, *args: Any, **kwargs: Any) -> None:
        self.log(logging.INFO, message, *args, **kwargs)

    def error(self, message: str, *args: Any, **kwargs: Any) -> None:
        self.log(logging.ERROR, message, *args, **kwargs)

    def debug(self, message: str, *args: Any, **kwargs: Any) -> None:
        self.log(logging.DEBUG, message, *args, **kwargs)

    def write_request(self, record: dict[str, Any]) -> None:
        with self.requests_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")


@dataclass
class RequestRecord:
    page_index: int
    page_url: str
    request_id: str
    hop: int
    sequence: int
    method: str
    url: str
    resource_type: str
    start_monotonic: float
    start_wall: str
    start_cdp: float | None = None
    end_cdp: float | None = None
    end_monotonic: float | None = None
    end_wall: str | None = None
    headers: dict[str, Any] = field(default_factory=dict)
    extra_request_headers: dict[str, Any] | None = None
    response_headers: dict[str, Any] = field(default_factory=dict)
    extra_response_headers: dict[str, Any] | None = None
    post_data_bytes: int | None = 0
    status: int | None = None
    status_text: str = ""
    response_encoded_bytes: int | None = None
    data_received_bytes: int = 0
    loading_finished_bytes: int | None = None
    from_cache: bool = False
    cache_hit: bool = False
    failed: bool = False
    error: str | None = None
    incomplete: bool = False
    emitted: bool = False
    output: dict[str, Any] | None = None

    def upload_accounting(self) -> tuple[int, int, int, str]:
        headers = self.extra_request_headers or self.headers
        header_bytes = request_line_bytes(self.method, self.url) + headers_bytes(headers) + 2
        body_bytes = self.post_data_bytes or 0
        basis = (
            "estimated_from_cdp_raw_request_headers_plus_post_data"
            if self.extra_request_headers is not None
            else "estimated_http1_request_line_headers_plus_post_data"
        )
        return header_bytes + body_bytes, header_bytes, body_bytes, basis

    def download_accounting(self) -> tuple[int, int, int, str]:
        header_estimate = response_header_estimate(self)
        reported = self.loading_finished_bytes
        chunks = self.data_received_bytes
        response_encoded = self.response_encoded_bytes or 0
        if reported is not None and reported > 0:
            total = int(reported)
            return total, header_estimate, max(0, total - header_estimate), "cdp_loadingFinished_encodedDataLength"
        if chunks > 0:
            total = chunks + header_estimate
            return total, header_estimate, chunks, "cdp_dataReceived_body_plus_estimated_response_headers"
        if response_encoded > 0:
            total = int(response_encoded) + header_estimate
            return total, header_estimate, int(response_encoded), "cdp_response_encodedDataLength_plus_estimated_headers"
        if reported == 0 or self.status in {204, 304}:
            return header_estimate, header_estimate, 0, "estimated_response_headers_only"
        return 0, 0, 0, "unavailable"

    def to_dict(self, price_usd_per_gb: float) -> dict[str, Any]:
        end = self.end_monotonic if self.end_monotonic is not None else time.monotonic()
        if self.start_cdp is not None and self.end_cdp is not None:
            duration = max(0.0, self.end_cdp - self.start_cdp)
        else:
            duration = max(0.0, end - self.start_monotonic)
        if self.cache_hit:
            # requestServedFromCache means no new upstream transfer. Other cache
            # flags (for example a revalidated disk-cache response) still count.
            upload = upload_header = upload_body = 0
            download = download_header = download_body = 0
            upload_basis = "cache_hit_no_network_upload"
            download_basis = "cache_hit_no_network_download"
        else:
            upload, upload_header, upload_body, upload_basis = self.upload_accounting()
            download, download_header, download_body, download_basis = self.download_accounting()
        total = upload + download
        return {
            "page": self.page_index,
            "page_url": redact_url(self.page_url),
            "request": self.sequence,
            "hop": self.hop,
            "request_id": self.request_id,
            "method": self.method,
            "url": redact_url(self.url),
            "resource_type": self.resource_type,
            "status": self.status,
            "start_time": self.start_wall,
            "end_time": self.end_wall or utc_now(),
            "duration_seconds": round(duration, 6),
            "upload_bytes": upload,
            "upload_header_bytes_estimate": upload_header,
            "upload_body_bytes": upload_body,
            "download_bytes": download,
            "download_header_bytes_estimate": download_header,
            "download_body_bytes_estimate": download_body,
            "total_bytes": total,
            "estimated_cost_usd": cost_for_bytes(total, price_usd_per_gb),
            "upload_bytes_basis": upload_basis,
            "download_bytes_basis": download_basis,
            "from_cache": self.from_cache,
            "cache_hit": self.cache_hit,
            "failed": self.failed,
            "incomplete": self.incomplete,
            "error": sanitize_text(self.error) if self.error else None,
        }


class NetworkRecorder:
    """Collect CDP Network events, including each redirect hop."""

    def __init__(self, logger: RunLogger, page_index: int, page_url: str, price: float):
        self.logger = logger
        self.page_index = page_index
        self.page_url = page_url
        self.price = price
        self.records: list[RequestRecord] = []
        self.active: dict[str, RequestRecord] = {}
        self.last_hop: dict[str, int] = {}
        self.pending_request_headers: dict[str, dict[str, Any]] = {}
        self.pending_response_headers: dict[str, dict[str, Any]] = {}

    def attach(self, client: Any) -> None:
        client.on("Network.requestWillBeSent", self._on_request)
        client.on("Network.requestWillBeSentExtraInfo", self._on_request_extra)
        client.on("Network.responseReceived", self._on_response)
        client.on("Network.responseReceivedExtraInfo", self._on_response_extra)
        client.on("Network.dataReceived", self._on_data)
        client.on("Network.loadingFinished", self._on_finished)
        client.on("Network.loadingFailed", self._on_failed)
        client.on("Network.requestServedFromCache", self._on_cache)

    @staticmethod
    def _wall_time(params: dict[str, Any]) -> str:
        wall = as_float(params.get("wallTime"))
        if wall is not None:
            try:
                return datetime.fromtimestamp(wall, timezone.utc).isoformat()
            except (OverflowError, OSError, ValueError):
                pass
        return utc_now()

    def _on_request_extra(self, params: dict[str, Any]) -> None:
        request_id = params.get("requestId")
        if not request_id:
            return
        headers = params.get("headers") or {}
        record = self.active.get(request_id)
        if record is not None:
            record.extra_request_headers = headers
        else:
            self.pending_request_headers[request_id] = headers

    def _on_response_extra(self, params: dict[str, Any]) -> None:
        request_id = params.get("requestId")
        if not request_id:
            return
        headers = params.get("headers") or {}
        record = self.active.get(request_id)
        if record is not None:
            record.extra_response_headers = headers
        else:
            self.pending_response_headers[request_id] = headers

    def _on_request(self, params: dict[str, Any]) -> None:
        request_id = params.get("requestId")
        request = params.get("request") or {}
        url = request.get("url") or ""
        if not request_id:
            return
        if urlsplit(url).scheme not in {"http", "https"}:
            return

        redirect = params.get("redirectResponse")
        old = self.active.get(request_id)
        if old is not None:
            if not redirect:
                # Duplicate notification; do not count the same hop twice.
                return
            self.active.pop(request_id, None)
            old.status = as_int(redirect.get("status"), old.status)
            old.status_text = redirect.get("statusText") or old.status_text
            old.response_headers = redirect.get("headers") or old.response_headers
            old.response_encoded_bytes = as_int(
                redirect.get("encodedDataLength"), old.response_encoded_bytes
            )
            old.loading_finished_bytes = as_int(redirect.get("encodedDataLength"))
            old.end_cdp = as_float(params.get("timestamp"))
            old.end_monotonic = time.monotonic()
            old.end_wall = utc_now()
            self._finalize(old)

        hop = self.last_hop.get(request_id, 0) + 1
        self.last_hop[request_id] = hop
        method = request.get("method") or "GET"
        post_data = request.get("postData")
        entries = request.get("postDataEntries")
        if post_data is not None:
            post_bytes: int | None = len(str(post_data).encode("utf-8"))
        elif entries is not None:
            post_bytes = sum(len(str(item.get("bytes", "")).encode("utf-8")) for item in entries)
        elif request.get("hasPostData"):
            content_length = None
            for key, value in header_items(request.get("headers")):
                if key.lower() == "content-length":
                    content_length = as_int(value)
                    break
            post_bytes = content_length
        else:
            post_bytes = 0

        record = RequestRecord(
            page_index=self.page_index,
            page_url=self.page_url,
            request_id=request_id,
            hop=hop,
            sequence=len(self.records) + 1,
            method=method,
            url=url,
            resource_type=(params.get("type") or "other").lower(),
            start_monotonic=time.monotonic(),
            start_wall=self._wall_time(params),
            start_cdp=as_float(params.get("timestamp")),
            headers=request.get("headers") or {},
            extra_request_headers=self.pending_request_headers.pop(request_id, None),
            extra_response_headers=self.pending_response_headers.pop(request_id, None),
            post_data_bytes=post_bytes,
        )
        self.records.append(record)
        self.active[request_id] = record

    def _on_response(self, params: dict[str, Any]) -> None:
        record = self.active.get(params.get("requestId"))
        if record is None:
            return
        response = params.get("response") or {}
        record.status = as_int(response.get("status"), record.status)
        record.status_text = response.get("statusText") or record.status_text
        record.response_headers = response.get("headers") or record.response_headers
        record.response_encoded_bytes = as_int(
            response.get("encodedDataLength"), record.response_encoded_bytes
        )
        record.from_cache = bool(
            response.get("fromDiskCache")
            or response.get("fromPrefetchCache")
            or response.get("fromServiceWorker")
        )

    def _on_data(self, params: dict[str, Any]) -> None:
        record = self.active.get(params.get("requestId"))
        if record is None:
            return
        record.data_received_bytes += as_int(
            params.get("encodedDataLength", params.get("dataLength")), 0
        ) or 0

    def _on_cache(self, params: dict[str, Any]) -> None:
        record = self.active.get(params.get("requestId"))
        if record is not None:
            record.cache_hit = True
            record.from_cache = True

    def _finish_active(self, request_id: str, params: dict[str, Any], failed: bool) -> None:
        record = self.active.pop(request_id, None)
        if record is None:
            return
        record.end_cdp = as_float(params.get("timestamp"))
        record.end_monotonic = time.monotonic()
        record.end_wall = utc_now()
        record.failed = failed
        if failed:
            record.error = params.get("errorText") or params.get("blockedReason") or "network loading failed"
        else:
            record.loading_finished_bytes = as_int(params.get("encodedDataLength"))
        self._finalize(record)

    def _on_finished(self, params: dict[str, Any]) -> None:
        self._finish_active(params.get("requestId"), params, failed=False)

    def _on_failed(self, params: dict[str, Any]) -> None:
        self._finish_active(params.get("requestId"), params, failed=True)

    def _finalize(self, record: RequestRecord) -> None:
        if record.emitted:
            return
        if record.end_monotonic is None:
            record.end_monotonic = time.monotonic()
        if record.end_wall is None:
            record.end_wall = utc_now()
        record.output = record.to_dict(self.price)
        record.emitted = True
        self.logger.write_request(record.output)
        output = record.output
        self.logger.info(
            "HTTP page=%03d req=%03d hop=%d %s %s status=%s upload=%dB download=%dB "
            "total=%dB time=%.3fs cache=%s failed=%s incomplete=%s download_basis=%s",
            output["page"], output["request"], output["hop"], output["method"],
            output["url"], output["status"], output["upload_bytes"], output["download_bytes"],
            output["total_bytes"], output["duration_seconds"], output["cache_hit"],
            output["failed"], output["incomplete"], output["download_bytes_basis"],
        )

    async def wait_for_idle(self, timeout: float) -> None:
        deadline = time.monotonic() + max(0.0, timeout)
        while self.active and time.monotonic() < deadline:
            await asyncio.sleep(0.1)

    def finish_page(self, reason: str = "Page cleanup reached before request finished") -> None:
        for record in list(self.active.values()):
            record.incomplete = True
            record.failed = True
            record.error = reason
            record.end_monotonic = time.monotonic()
            record.end_wall = utc_now()
            self._finalize(record)
        self.active.clear()
        # This also covers an event delivered after the active map was changed.
        for record in self.records:
            if not record.emitted:
                record.incomplete = True
                record.failed = True
                record.error = record.error or reason
                self._finalize(record)

    def output_records(self) -> list[dict[str, Any]]:
        return [record.output for record in self.records if record.output is not None]

    def main_document_status(self, final_url: str | None = None) -> int | None:
        candidates = [
            record for record in self.records
            if record.resource_type == "document" and record.status is not None
        ]
        if final_url:
            target = urlsplit(final_url)
            target_key = (target.scheme, target.netloc, target.path, target.query)
            for record in reversed(candidates):
                candidate = urlsplit(record.url)
                candidate_key = (candidate.scheme, candidate.netloc, candidate.path, candidate.query)
                if candidate_key == target_key:
                    return record.status
        # Redirects reuse a request ID; the last document hop is the best fallback.
        return candidates[-1].status if candidates else None


def page_totals(requests: list[dict[str, Any]], price: float) -> dict[str, Any]:
    upload = sum(item["upload_bytes"] for item in requests)
    download = sum(item["download_bytes"] for item in requests)
    total = upload + download
    return {
        "request_count": len(requests),
        "upload_bytes": upload,
        "download_bytes": download,
        "total_bytes": total,
        "estimated_cost_usd": cost_for_bytes(total, price),
    }


def failed_page_result(index: int, url: str, error: str, price: float) -> dict[str, Any]:
    return {
        "index": index,
        "url": redact_url(url),
        "final_url": redact_url(url),
        "title": "",
        "status": None,
        "success": False,
        "error": sanitize_text(error),
        "navigation_seconds": 0.0,
        "page_seconds": 0.0,
        "extracted_text_chars": 0,
        "content_file": None,
        **page_totals([], price),
        "requests": [],
    }


async def scrape_one(
    browser: Any,
    index: int,
    url: str,
    args: argparse.Namespace,
    logger: RunLogger,
    run_dir: Path,
    price: float,
) -> dict[str, Any]:
    page_started = time.monotonic()
    context = None
    recorder: NetworkRecorder | None = None
    navigation_seconds: float | None = None
    error: str | None = None
    response = None
    title = ""
    final_url = url
    text = ""
    content_path: str | None = None

    try:
        context = await browser.new_context(
            viewport={"width": 1280, "height": 800}, user_agent=DEFAULT_USER_AGENT
        )
        page = await context.new_page()
        page.set_default_timeout(args.timeout_ms)
        recorder = NetworkRecorder(logger, index, url, price)
        client = await context.new_cdp_session(page)
        recorder.attach(client)
        await client.send("Network.enable")
        try:
            await client.send("Network.setCacheDisabled", {"cacheDisabled": True})
        except Exception as exc:
            logger.info("PAGE=%03d cache disable warning: %s", index, sanitize_text(exc))
        if args.resource_mode == "text":
            # Lightpanda-specific loading controls; full mode is the default.
            await client.send(
                "LP.configureLoading",
                {
                    "subFrame": False,
                    "worker": False,
                    "externalStylesheets": False,
                    "images": False,
                    "beacon": False,
                    "media": False,
                },
            )

        navigation_started = time.monotonic()
        response = await page.goto(url, wait_until="domcontentloaded", timeout=args.timeout_ms)
        navigation_seconds = time.monotonic() - navigation_started
        if args.idle_timeout_ms > 0:
            try:
                await page.wait_for_load_state("networkidle", timeout=args.idle_timeout_ms)
            except Exception as exc:
                logger.info("PAGE=%03d network-idle wait ended: %s", index, sanitize_text(exc))
        if recorder is not None:
            await recorder.wait_for_idle(timeout=2.0)

        title = await page.title()
        final_url = page.url
        extract_timeout = min(10_000, args.timeout_ms)
        try:
            text = await page.locator("#mw-content-text").inner_text(timeout=extract_timeout)
        except Exception:
            text = await page.locator("body").inner_text(timeout=extract_timeout)
        text = text.strip()
        if args.save_content:
            content_dir = run_dir / "extracted"
            content_dir.mkdir(parents=True, exist_ok=True)
            content_path = content_dir / f"{index:03d}.txt"
            content_path.write_text(
                f"{title}\n{final_url}\n\n{text}\n", encoding="utf-8"
            )
    except Exception as exc:
        error = sanitize_text(f"{type(exc).__name__}: {exc}")
        logger.error("PAGE=%03d URL=%s ERROR=%s", index, redact_url(url), error)
        logger.debug("PAGE=%03d exception detail\n%s", index, sanitize_text(traceback.format_exc()))
    finally:
        if recorder is not None:
            await recorder.wait_for_idle(timeout=1.0)
            recorder.finish_page()
        if context is not None:
            try:
                await context.close()
            except Exception as exc:
                logger.info("PAGE=%03d context close warning: %s", index, sanitize_text(exc))
        if recorder is not None:
            recorder.finish_page("Browser context closed before request finished")

    if navigation_seconds is None:
        navigation_seconds = 0.0
    status = response.status if response is not None else (
        recorder.main_document_status(final_url) if recorder is not None else None
    )
    if error is None and status is not None and status >= 400:
        error = f"HTTP {status}"
    requests = recorder.output_records() if recorder is not None else []
    totals = page_totals(requests, price)
    result = {
        "index": index,
        "url": redact_url(url),
        "final_url": redact_url(final_url),
        "title": title,
        "status": status,
        "success": error is None and status is not None and status < 400,
        "error": error,
        "navigation_seconds": round(navigation_seconds, 6),
        "page_seconds": round(time.monotonic() - page_started, 6),
        "extracted_text_chars": len(text),
        "content_file": str(content_path) if content_path else None,
        **totals,
        "requests": requests,
    }
    logger.info(
        "PAGE_END page=%03d status=%s success=%s requests=%d upload=%dB download=%dB "
        "total=%dB navigation=%.3fs page=%.3fs error=%s",
        index, status, result["success"], result["request_count"], result["upload_bytes"],
        result["download_bytes"], result["total_bytes"], result["navigation_seconds"],
        result["page_seconds"], error or "none",
    )
    return result


def calculate_totals(pages: list[dict[str, Any]], elapsed_seconds: float) -> dict[str, Any]:
    requests = [request for page in pages for request in page["requests"]]
    upload = sum(request["upload_bytes"] for request in requests)
    download = sum(request["download_bytes"] for request in requests)
    total = upload + download
    successful = sum(1 for page in pages if page["success"])
    total_page_seconds = sum(page["page_seconds"] for page in pages)
    total_navigation_seconds = sum(page["navigation_seconds"] for page in pages)
    total_request_seconds = sum(request["duration_seconds"] for request in requests)
    return {
        "requested_pages": len(pages),
        "successful_pages": successful,
        "failed_pages": len(pages) - successful,
        "http_requests": len(requests),
        "total_upload_bytes": upload,
        "total_download_bytes": download,
        "total_bytes": total,
        "total_upload_gb": upload / DECIMAL_GB,
        "total_download_gb": download / DECIMAL_GB,
        "total_gb": total / DECIMAL_GB,
        "total_elapsed_seconds": round(elapsed_seconds, 6),
        "total_navigation_seconds": round(total_navigation_seconds, 6),
        "total_page_seconds": round(total_page_seconds, 6),
        "total_request_duration_seconds": round(total_request_seconds, 6),
        "average_page_seconds": round(total_page_seconds / len(pages), 6) if pages else 0.0,
        "average_request_seconds": round(total_request_seconds / len(requests), 6) if requests else 0.0,
    }


def kasaro_summary(totals: dict[str, Any], price: float) -> dict[str, Any]:
    estimated_total = totals["total_bytes"]
    successful = totals["successful_pages"]
    estimated_cost = cost_for_bytes(estimated_total, price)
    cost_per_successful_page = estimated_cost / successful if successful else None
    return {
        "price_usd_per_gb": price,
        "bytes_per_gb": DECIMAL_GB,
        "cost_scope": "Variable proxy bandwidth only; excludes minimum top-up, credits, taxes, and Lightpanda/infrastructure charges.",
        "estimated_upload_bytes": totals["total_upload_bytes"],
        "estimated_download_bytes": totals["total_download_bytes"],
        "estimated_total_bytes": estimated_total,
        "estimated_cost_usd": estimated_cost,
        "estimated_cost_per_successful_page_usd": cost_per_successful_page,
        "estimated_cost_per_1000_successful_pages_usd": (
            cost_per_successful_page * 1000 if cost_per_successful_page is not None else None
        ),
        "measurement_note": (
            "Estimates use CDP-observed application traffic. Kasaro counts upstream "
            "encrypted TLS traffic and forwarded headers; use its console for actual billing."
        ),
        "actual": None,
    }


def load_kasaro_usage(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    upload = as_int(data.get("uploaded_bytes", data.get("upload_bytes")))
    download = as_int(data.get("downloaded_bytes", data.get("download_bytes")))
    total = as_int(data.get("total_bytes"))
    if upload is None and download is None and total is None:
        raise ValueError(
            "Usage JSON needs uploaded_bytes/downloaded_bytes or total_bytes."
        )
    if upload is not None and upload < 0 or download is not None and download < 0 or total is not None and total < 0:
        raise ValueError("Usage byte counts cannot be negative.")
    if upload is not None and download is not None:
        total = upload + download
    elif total is None:
        total = (upload or 0) + (download or 0)
    return {
        "uploaded_bytes": upload,
        "downloaded_bytes": download,
        "total_bytes": total,
        "source": "manual Kasaro console usage export for this run",
    }


def attach_actual_usage(report: dict[str, Any], usage: dict[str, Any]) -> None:
    price = report["kasaro"]["price_usd_per_gb"]
    total = usage["total_bytes"]
    usage["cost_usd"] = cost_for_bytes(total, price)
    estimated = report["kasaro"]["estimated_total_bytes"]
    usage["variance_from_cdp_estimate_bytes"] = total - estimated
    usage["note"] = (
        "Run-level actual usage only; Kasaro does not provide per-request attribution here. "
        "Allow for asynchronous reporting (usually within 15 minutes)."
    )
    report["kasaro"]["actual"] = usage


def write_reports(run_dir: Path, report: dict[str, Any], logger: RunLogger | None = None) -> None:
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    summary = {
        "run": report["run"],
        "totals": report["totals"],
        "kasaro": report["kasaro"],
    }
    (run_dir / "summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    with (run_dir / "requests.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=REQUEST_CSV_FIELDS, extrasaction="ignore")
        writer.writeheader()
        for page in report["pages"]:
            for request in page["requests"]:
                writer.writerow(request)

    totals = report["totals"]
    kasaro = report["kasaro"]
    lines = [
        "# Wikipedia Lightpanda + Kasaro benchmark",
        "",
        f"Run: `{report['run']['started_at']}`",
        f"Pages: **{totals['requested_pages']}** (successful {totals['successful_pages']}, failed {totals['failed_pages']})",
        f"HTTP requests/hops: **{totals['http_requests']}**",
        "",
        "## Bandwidth and time totals (CDP estimates)",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Upload | {totals['total_upload_bytes']:,} bytes ({totals['total_upload_gb']:.9f} GB) |",
        f"| Download | {totals['total_download_bytes']:,} bytes ({totals['total_download_gb']:.9f} GB) |",
        f"| Total | {totals['total_bytes']:,} bytes ({totals['total_gb']:.9f} GB) |",
        f"| Elapsed time | {totals['total_elapsed_seconds']:.3f} s |",
        f"| Sum of page times | {totals['total_page_seconds']:.3f} s |",
        f"| Sum of request durations | {totals['total_request_duration_seconds']:.3f} s |",
        f"| Average page time | {totals['average_page_seconds']:.3f} s |",
        f"| Average request time | {totals['average_request_seconds']:.3f} s |",
        "",
        "## Kasaro cost",
        "",
        f"Rate: **${kasaro['price_usd_per_gb']:.2f}/GB**, where 1 GB = 1,000,000,000 bytes.",
        "",
        kasaro.get("cost_scope", "Variable proxy bandwidth cost only."),
        "",
        f"Estimated cost from CDP bytes: **{format_usd(kasaro['estimated_cost_usd'])}**.",
        f"Estimated cost per successful page: **{format_usd(kasaro['estimated_cost_per_successful_page_usd'])}**.",
        f"Estimated cost per 1,000 successful pages: **{format_usd(kasaro['estimated_cost_per_1000_successful_pages_usd'], 4)}**.",
        "",
    ]
    actual = kasaro.get("actual")
    if actual:
        lines.extend(
            [
                f"Actual Kasaro run total: **{actual['total_bytes']:,} bytes**; cost **${actual['cost_usd']:.10f}**.",
                f"Actual minus CDP estimate: **{actual['variance_from_cdp_estimate_bytes']:,} bytes**.",
                "",
                actual["note"],
                "",
            ]
        )
    else:
        lines.extend(
            [
                "Actual invoice cost is not inferred from CDP. After Kasaro's reporting delay, "
                "export the run's uploaded/downloaded byte totals and rerun with `--report-only`.",
                "",
            ]
        )
    lines.extend(
        [
            "## Measurement notes",
            "",
            "- Upload bytes are estimates from the CDP request line, headers, and available POST data; HTTP/2 framing, TLS records, and connection overhead are not visible.",
            "- Download bytes use `Network.loadingFinished.encodedDataLength` when available, with documented fallbacks for older Lightpanda/CDP implementations.",
            "- Kasaro bills uploaded + downloaded upstream bytes, including encrypted TLS traffic; its console is authoritative.",
            "- Fresh contexts and disabled cache are requested for a cold-load measurement. Definitive requestServedFromCache hits are excluded from network/cost totals; other cache flags are retained in request rows.",
            "",
            "## Per-page results",
            "",
            "| # | URL | Status | Requests | Upload bytes | Download bytes | Total bytes | Page seconds | Est. cost USD |",
            "|---:|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for page in report["pages"]:
        lines.append(
            f"| {page['index']} | {page['url']} | {page['status'] or '-'} | {page['request_count']} | "
            f"{page['upload_bytes']:,} | {page['download_bytes']:,} | {page['total_bytes']:,} | "
            f"{page['page_seconds']:.3f} | {page['estimated_cost_usd']:.10f} |"
        )
    lines.extend(
        [
            "",
            "Detailed per-HTTP-request data: `requests.csv`, `requests.jsonl`, and `report.json`.",
            "Human-readable console/file log: `run.log`.",
            "",
        ]
    )
    (run_dir / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    if logger:
        logger.info(
            "SUMMARY pages=%d successful=%d failed=%d http_requests=%d upload=%dB download=%dB "
            "total=%dB elapsed=%.3fs estimated_kasaro_cost=$%.10f",
            totals["requested_pages"], totals["successful_pages"], totals["failed_pages"],
            totals["http_requests"], totals["total_upload_bytes"], totals["total_download_bytes"],
            totals["total_bytes"], totals["total_elapsed_seconds"], kasaro["estimated_cost_usd"],
        )
        if actual:
            logger.info(
                "KASARO_ACTUAL total=%dB cost=$%.10f variance=%dB",
                actual["total_bytes"], actual["cost_usd"], actual["variance_from_cdp_estimate_bytes"],
            )


async def run_benchmark(
    args: argparse.Namespace,
    config: ConnectionConfig,
    urls: list[str],
    run_dir: Path,
    logger: RunLogger,
    price: float,
) -> dict[str, Any]:
    started_at = utc_now()
    started = time.monotonic()
    pages: list[dict[str, Any]] = []
    logger.info(
        "RUN_START pages=%d endpoint=%s resource_mode=%s price_usd_per_gb=%.2f "
        "session_max_pages=%d session_max_seconds=%.1f",
        len(urls), config.endpoint, args.resource_mode, price,
        args.session_max_pages, args.session_max_seconds,
    )
    async with async_playwright() as playwright:
        browser = None
        connection_started = 0.0
        pages_on_connection = 0
        connection_count = 0

        async def close_connection() -> None:
            nonlocal browser
            if browser is not None:
                try:
                    await browser.close()
                except Exception as exc:
                    logger.info("Browser disconnect warning: %s", sanitize_text(exc))
                finally:
                    browser = None

        async def open_connection() -> None:
            nonlocal browser, connection_started, pages_on_connection, connection_count
            await close_connection()
            last_error: Exception | None = None
            for attempt in range(3):
                try:
                    browser = await playwright.chromium.connect_over_cdp(
                        config.endpoint,
                        timeout=max(1000, args.timeout_ms),
                    )
                    connection_count += 1
                    connection_started = time.monotonic()
                    pages_on_connection = 0
                    logger.info(
                        "CDP_CONNECT connection=%d pages_per_connection=%d session_max_seconds=%.1f",
                        connection_count, args.session_max_pages, args.session_max_seconds,
                    )
                    return
                except Exception as exc:
                    last_error = exc
                    browser = None
                    logger.error(
                        "CDP_CONNECT_FAILED attempt=%d error=%s",
                        attempt + 1, sanitize_text(f"{type(exc).__name__}: {exc}"),
                    )
                    if attempt < 2:
                        await asyncio.sleep(2 ** attempt)
            if last_error is not None:
                raise last_error

        try:
            # Initial connection failure is fatal and is handled by main().
            await open_connection()
            for index, url in enumerate(urls, 1):
                try:
                    if (
                        browser is None
                        or not browser.is_connected()
                        or pages_on_connection >= args.session_max_pages
                        or time.monotonic() - connection_started >= args.session_max_seconds
                    ):
                        await open_connection()
                except Exception as exc:
                    # Preserve a complete report even if a mid-run reconnect fails.
                    error = sanitize_text(f"{type(exc).__name__}: {exc}")
                    logger.error("CDP_RECONNECT_FAILED page=%03d error=%s", index, error)
                    for remaining in range(index, len(urls) + 1):
                        pages.append(failed_page_result(remaining, urls[remaining - 1], error, price))
                    break

                logger.info(
                    "PAGE_START page=%03d/%03d connection=%d url=%s",
                    index, len(urls), connection_count, redact_url(url),
                )
                try:
                    result = await scrape_one(browser, index, url, args, logger, run_dir, price)
                except Exception as exc:
                    # Keep the run going and preserve a failed page in the report.
                    error = sanitize_text(f"{type(exc).__name__}: {exc}")
                    logger.error("PAGE=%03d UNHANDLED_ERROR=%s", index, error)
                    result = failed_page_result(index, url, error, price)
                pages.append(result)
                pages_on_connection += 1
                if args.delay_seconds > 0 and index < len(urls):
                    await asyncio.sleep(args.delay_seconds)
        finally:
            await close_connection()

    elapsed = time.monotonic() - started
    totals = calculate_totals(pages, elapsed)
    report = {
        "schema_version": 1,
        "run": {
            "started_at": started_at,
            "finished_at": utc_now(),
            "elapsed_seconds": round(elapsed, 6),
            "cdp_endpoint_safe": config.safe_endpoint,
            "proxy_id": config.proxy_id,
            "urls_file": str(args.urls_file),
            "resource_mode": args.resource_mode,
            "timeout_ms": args.timeout_ms,
            "idle_timeout_ms": args.idle_timeout_ms,
            "delay_seconds": args.delay_seconds,
            "session_max_pages": args.session_max_pages,
            "session_max_seconds": args.session_max_seconds,
            "cdp_connections": connection_count,
            "save_content": args.save_content,
        },
        "pages": pages,
        "totals": totals,
        "kasaro": kasaro_summary(totals, price),
    }
    write_reports(run_dir, report, logger)
    logger.info("REPORT_DIR %s", run_dir)
    return report


def report_only(args: argparse.Namespace) -> int:
    run_dir = Path(args.report_only)
    report_path = run_dir / "report.json"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    if args.kasaro_usage_json:
        usage = load_kasaro_usage(Path(args.kasaro_usage_json))
        attach_actual_usage(report, usage)
    write_reports(run_dir, report)
    print(json.dumps({"run_dir": str(run_dir), "kasaro": report["kasaro"]}, indent=2))
    return 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--urls-file", type=Path, default=Path(__file__).with_name("urls.txt"))
    parser.add_argument("--output-dir", type=Path, default=Path("reports"))
    parser.add_argument("--expected-count", type=int, default=100)
    parser.add_argument("--allow-other-count", action="store_true", help="Allow a small smoke-test URL count")
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--timeout-ms", type=int, default=45_000)
    parser.add_argument("--idle-timeout-ms", type=int, default=5_000)
    parser.add_argument("--delay-seconds", type=float, default=1.0)
    parser.add_argument(
        "--session-max-pages", type=int, default=10,
        help="Reconnect before this many pages on one cloud CDP connection (default: 10)",
    )
    parser.add_argument(
        "--session-max-seconds", type=float, default=300.0,
        help="Reconnect before this age on one cloud CDP connection (default: 300; cloud limit: 900)",
    )
    parser.add_argument("--resource-mode", choices=("full", "text"), default="full")
    parser.add_argument("--save-content", action="store_true")
    parser.add_argument("--price-usd-per-gb", type=float, default=None)
    parser.add_argument(
        "--report-only", metavar="RUN_DIR",
        help="Regenerate reports from an existing report.json; do not scrape again",
    )
    parser.add_argument(
        "--kasaro-usage-json", type=Path,
        help="For --report-only: JSON with uploaded_bytes/downloaded_bytes or total_bytes",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.report_only:
        try:
            return report_only(args)
        except Exception as exc:
            print(f"Report reconciliation failed: {sanitize_text(exc)}", file=sys.stderr)
            return 1

    try:
        urls = load_urls(args.urls_file, args.expected_count, args.allow_other_count)
        if args.validate_only:
            print(f"Validated {len(urls)} Wikipedia URLs in {args.urls_file}")
            return 0
        config = build_connection_config()
        price = args.price_usd_per_gb
        if price is None:
            price = float(os.getenv("KASARO_PRICE_USD_PER_GB", DEFAULT_KASARO_PRICE))
        if not math.isfinite(price) or price <= 0:
            raise ValueError("Kasaro price must be a finite number greater than zero")
        if (
            args.timeout_ms <= 0 or args.idle_timeout_ms < 0
            or not math.isfinite(args.delay_seconds) or args.delay_seconds < 0
            or args.session_max_pages <= 0
            or not math.isfinite(args.session_max_seconds) or args.session_max_seconds <= 0
        ):
            raise ValueError(
                "Timeouts/delay must be non-negative; session limits and timeout must be positive"
            )
        if args.session_max_seconds >= 900:
            raise ValueError("session-max-seconds must be below Lightpanda Cloud's 900-second CDP limit")
        if (
            args.session_max_seconds
            + (args.timeout_ms + args.idle_timeout_ms) / 1000
            + 60 >= 900
        ):
            raise ValueError(
                "Allow at least 60 seconds of margin below the 900-second CDP limit; "
                "reduce session-max-seconds or the page timeouts"
            )
    except Exception as exc:
        print(f"Configuration error: {sanitize_text(exc)}", file=sys.stderr)
        return 2

    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
    run_dir = args.output_dir / stamp
    run_dir.mkdir(parents=True, exist_ok=False)
    logger = RunLogger(run_dir)
    try:
        asyncio.run(run_benchmark(args, config, urls, run_dir, logger, price))
        return 0
    except Exception as exc:
        logger.error("RUN_FAILED %s", sanitize_text(f"{type(exc).__name__}: {exc}"))
        logger.debug("Run exception detail\n%s", sanitize_text(traceback.format_exc()))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
