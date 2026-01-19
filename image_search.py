"""
Image Search Module

Provides functionality to search Google Images for products
and filter out social media and non-image URLs.
"""

import requests
from urllib.parse import urlparse


# Blocked domains - social media, marketplaces, and sites that often redirect
BLOCKED_DOMAINS = {
    # Social Media
    "facebook.com",
    "www.facebook.com",
    "fb.com",
    "m.facebook.com",
    "twitter.com",
    "www.twitter.com",
    "x.com",
    "www.x.com",
    "instagram.com",
    "www.instagram.com",
    "tiktok.com",
    "www.tiktok.com",
    "linkedin.com",
    "www.linkedin.com",
    "pinterest.com",
    "www.pinterest.com",
    "pin.it",
    "reddit.com",
    "www.reddit.com",
    "snapchat.com",
    "www.snapchat.com",
    "youtube.com",
    "www.youtube.com",
    "youtu.be",
    "tumblr.com",
    "www.tumblr.com",
    # Common web page domains that might show up
    "google.com",
    "www.google.com",
    "amazon.com",
    "www.amazon.com",
    "ebay.com",
    "www.ebay.com",
    "wikipedia.org",
    "www.wikipedia.org",
    # URL shorteners (often used for tracking/redirects)
    "bit.ly",
    "goo.gl",
    "tinyurl.com",
    "ow.ly",
    "t.co",
}

# Valid image file extensions
VALID_IMAGE_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".gif",
    ".webp",
    ".bmp",
    ".svg",
    ".ico",
}


def is_valid_image_url(url: str) -> bool:
    """
    Validates that a URL is likely a direct image link and not a social media page.

    Args:
        url: The URL to validate

    Returns:
        True if valid image URL, False otherwise
    """
    try:
        parsed = urlparse(url)
        domain = parsed.netloc.lower()
        path = parsed.path.lower()

        # Check if domain is in blocked list
        # Also check if any blocked domain is a parent domain
        for blocked in BLOCKED_DOMAINS:
            if domain == blocked or domain.endswith("." + blocked):
                return False

        # Check if URL has a valid image extension
        has_valid_extension = any(path.endswith(ext) for ext in VALID_IMAGE_EXTENSIONS)

        # Additional checks for common patterns
        # Block URLs with query parameters that look like page IDs (not image CDN params)
        query = parsed.query.lower()
        if any(
            suspicious in query for suspicious in ["page=", "post=", "article=", "id="]
        ):
            # Allow if it has image extension or common CDN parameters
            if not has_valid_extension and not any(
                param in query for param in ["img=", "image=", "w=", "h=", "size="]
            ):
                return False

        # If it has a valid image extension, it's likely good
        if has_valid_extension:
            return True

        # For URLs without extension, be more strict
        # Allow only if path contains 'image', 'img', 'photo', or 'media' keywords
        # and doesn't look like a page URL
        if any(
            keyword in path
            for keyword in [
                "/image/",
                "/img/",
                "/photo/",
                "/media/",
                "/cdn/",
                "/static/",
            ]
        ):
            # But reject if it looks like a page (has .html, .htm, .php, .asp, etc.)
            if any(
                path.endswith(ext)
                for ext in [".html", ".htm", ".php", ".asp", ".aspx", ".jsp"]
            ):
                return False
            return True

        # Reject everything else
        return False

    except Exception:
        # If we can't parse the URL, reject it
        return False


class ImageSearchResult:
    """Result container for image search."""

    def __init__(self, image_urls: list[str], blocked_count: int, error: str | None = None):
        self.image_urls = image_urls
        self.blocked_count = blocked_count
        self.error = error
        self.success = error is None

    @property
    def found_count(self) -> int:
        return len(self.image_urls)


def search_product_images(
    product_name: str,
    api_key: str,
    search_engine_id: str,
    num_images: int = 5,
) -> ImageSearchResult:
    """
    Searches Google Images for a product and returns validated image URLs.

    Args:
        product_name: The product name or reference to search for
        api_key: Google Custom Search API key
        search_engine_id: Google Custom Search Engine ID
        num_images: Number of images to request (max 10)

    Returns:
        ImageSearchResult containing image URLs and metadata
    """
    url = "https://www.googleapis.com/customsearch/v1"

    params = {
        "q": product_name,
        "key": api_key,
        "cx": search_engine_id,
        "searchType": "image",
        "num": min(num_images, 10),  # API max is 10
    }

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        search_results = response.json()

        image_urls = []
        blocked_count = 0

        if "items" in search_results:
            for item in search_results["items"]:
                img_url = item["link"]
                if is_valid_image_url(img_url):
                    image_urls.append(img_url)
                else:
                    blocked_count += 1

        return ImageSearchResult(image_urls, blocked_count)

    except requests.exceptions.RequestException as e:
        return ImageSearchResult([], 0, error=str(e))
