import ipaddress
import re
import unicodedata
from html.parser import HTMLParser
from urllib.parse import urlsplit

import tldextract

from app.schemas.analysis import ExtractedUrlFeature, PreprocessedFeatures

# Strictly offline Public Suffix List extractor (no network updates).
_OFFLINE_TLD_EXTRACT = tldextract.TLDExtract(suffix_list_urls=())

_URL_PATTERN = re.compile(r"https?://[^\s<>\"'\]\)]+", re.IGNORECASE)
_WHITESPACE_PATTERN = re.compile(r"[ \t\r\f\v]+")
_NEWLINE_PATTERN = re.compile(r"\n{3,}")


class _SafeHTMLTextExtractor(HTMLParser):
    """Extract readable text and anchor hrefs from HTML without executing scripts."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._chunks: list[str] = []
        self._skip_depth = 0
        self.links: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        lower = tag.lower()
        if lower in {"script", "style"}:
            self._skip_depth += 1
            return
        if lower in {"br", "p", "div", "li", "tr", "h1", "h2", "h3", "h4"}:
            self._chunks.append("\n")
        if lower == "a":
            for attr_name, attr_val in attrs:
                if attr_name.lower() == "href" and attr_val:
                    self.links.append(attr_val.strip())

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in {"script", "style"} and self._skip_depth > 0:
            self._skip_depth -= 1

    def handle_data(self, data: str) -> None:
        if self._skip_depth == 0 and data:
            self._chunks.append(data)

    def get_text(self) -> str:
        return "".join(self._chunks)


def extract_text_and_links_from_html(html_content: str) -> tuple[str, list[str]]:
    """Safely strip HTML markup and return (readable_text, anchor_hrefs)."""
    if not html_content:
        return "", []
    parser = _SafeHTMLTextExtractor()
    parser.feed(html_content)
    parser.close()
    return parser.get_text(), parser.links


def normalize_text(raw_text: str) -> str:
    """Normalize Unicode and whitespace while preserving punctuation and phishing cues."""
    if not raw_text:
        return ""
    text = unicodedata.normalize("NFKC", raw_text)
    lines = [_WHITESPACE_PATTERN.sub(" ", line).strip() for line in text.splitlines()]
    joined = "\n".join(line for line in lines if line)
    return _NEWLINE_PATTERN.sub("\n\n", joined).strip()


def _is_ip_hostname(hostname: str | None) -> bool:
    if not hostname:
        return False
    cleaned = hostname.strip("[]")
    try:
        ipaddress.ip_address(cleaned)
        return True
    except ValueError:
        return False


def _extract_domain(hostname: str | None, is_ip: bool) -> str | None:
    if not hostname or is_ip:
        return None
    extracted = _OFFLINE_TLD_EXTRACT(hostname)
    if extracted.domain and extracted.suffix:
        return f"{extracted.domain}.{extracted.suffix}".lower()
    parts = [p for p in hostname.lower().split(".") if p]
    if len(parts) >= 2:
        return ".".join(parts[-2:])
    return hostname.lower()


def inspect_url_offline(raw_url: str) -> ExtractedUrlFeature | None:
    """Parse a URL offline and flag structural phishing indicators."""
    cleaned = raw_url.strip().rstrip(".,;:!?")
    if not cleaned:
        return None

    try:
        parsed = urlsplit(cleaned)
    except ValueError:
        return None

    if parsed.scheme.lower() not in {"http", "https"} or not parsed.netloc:
        return None

    hostname = parsed.hostname.lower() if parsed.hostname else None
    is_ip = _is_ip_hostname(hostname)
    domain = _extract_domain(hostname, is_ip)

    reasons: list[str] = []
    if is_ip:
        reasons.append("ip_address_host")
    if "@" in parsed.netloc:
        reasons.append("userinfo_in_url")
    if hostname and "xn--" in hostname:
        reasons.append("punycode_domain")
    if hostname and not is_ip and hostname.count(".") >= 3:
        reasons.append("excessive_subdomains")
    if parsed.port is not None and parsed.port not in {80, 443}:
        reasons.append("non_standard_port")
    if len(cleaned) > 120:
        reasons.append("excessive_url_length")

    return ExtractedUrlFeature(
        url=cleaned,
        scheme=parsed.scheme.lower(),
        hostname=hostname,
        domain=domain,
        is_ip_address=is_ip,
        has_suspicious_structure=bool(reasons),
        suspicious_reasons=reasons,
    )


def extract_sender_domain(sender: str) -> str | None:
    """Extract the domain portion from a sender email address."""
    if "@" not in sender:
        return None
    domain_part = sender.rsplit("@", 1)[-1].strip(" <>\"'").lower()
    return domain_part or None


def preprocess_email_content(
    *,
    sender: str,
    subject: str,
    plain_text: str,
    html_text: str | None = None,
) -> PreprocessedFeatures:
    """Normalize email text and extract URL/sender features completely offline."""
    html_readable, html_links = extract_text_and_links_from_html(html_text or "")
    combined_body = plain_text.strip() if plain_text.strip() else html_readable

    normalized = normalize_text(f"{subject}\n\n{combined_body}".strip())

    candidate_urls: list[str] = []
    candidate_urls.extend(_URL_PATTERN.findall(plain_text or ""))
    candidate_urls.extend(_URL_PATTERN.findall(html_readable))
    candidate_urls.extend(html_links)

    seen: set[str] = set()
    extracted_urls: list[ExtractedUrlFeature] = []
    for candidate in candidate_urls:
        feature = inspect_url_offline(candidate)
        if feature is not None and feature.url not in seen:
            seen.add(feature.url)
            extracted_urls.append(feature)

    return PreprocessedFeatures(
        normalized_text=normalized,
        urls=extracted_urls,
        url_count=len(extracted_urls),
        sender_domain=extract_sender_domain(sender),
    )
