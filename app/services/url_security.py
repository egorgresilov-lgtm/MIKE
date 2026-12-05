import ipaddress
import socket
from urllib.parse import urlsplit


class UnsafeMonitorURLError(ValueError):
    pass


def validate_public_http_url(url: str) -> str:
    try:
        parsed = urlsplit(url)
        host = parsed.hostname
        port = parsed.port or (443 if parsed.scheme.lower() == "https" else 80)
    except ValueError as exc:
        raise UnsafeMonitorURLError("Invalid monitor URL") from exc

    if parsed.scheme.lower() not in {"http", "https"} or not host:
        raise UnsafeMonitorURLError("Monitor URL must use HTTP or HTTPS")
    if parsed.username is not None or parsed.password is not None:
        raise UnsafeMonitorURLError("Credentials in monitor URLs are not allowed")

    normalized_host = host.rstrip(".").lower()
    if normalized_host == "localhost" or normalized_host.endswith((".localhost", ".local")):
        raise UnsafeMonitorURLError("Monitor host must resolve to a public address")

    try:
        addresses = {ipaddress.ip_address(normalized_host)}
    except ValueError:
        try:
            records = socket.getaddrinfo(
                normalized_host,
                port,
                type=socket.SOCK_STREAM,
            )
        except (OSError, UnicodeError, ValueError) as exc:
            raise UnsafeMonitorURLError("Monitor host could not be resolved") from exc

        addresses = set()
        for record in records:
            try:
                address = ipaddress.ip_address(record[4][0].split("%", 1)[0])
            except (IndexError, ValueError):
                continue
            addresses.add(address)

    if not addresses or any(not address.is_global for address in addresses):
        raise UnsafeMonitorURLError("Monitor host must resolve only to public addresses")

    return url