import ipaddress
import socket
from urllib.parse import urlsplit


class BlockedUrlError(Exception):
    pass


class UrlGuard:
    def __init__(self, blocked_domains: list[str] | None = None) -> None:
        self._blocked_domains = [domain.lower().strip(".") for domain in blocked_domains or []]

    @staticmethod
    def _is_public_host(host: str) -> bool:
        try:
            infos = socket.getaddrinfo(host, None)
        except socket.gaierror:
            return False
        try:
            return bool(infos) and all(ipaddress.ip_address(info[4][0]).is_global for info in infos)
        except ValueError:
            return False

    def is_allowed(self, url: str) -> bool:
        try:
            parts = urlsplit(url)
        except ValueError:
            return False
        host = (parts.hostname or "").lower()
        if parts.scheme not in ("http", "https") or not host:
            return False
        if any(host == domain or host.endswith("." + domain) for domain in self._blocked_domains):
            return False
        return self._is_public_host(host)
