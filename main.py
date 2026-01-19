"""
Maystro Image Search - CLI

Command-line interface for product image search.
"""

from image_search import search_product_images
from dotenv import load_dotenv
import os

load_dotenv()

try:
    API_KEY = os.getenv("CSE_API_KEY")
    SEARCH_ENGINE_ID = os.getenv("CSE_ID")
except Exception as e:
    print(f"Error: {e}")
    exit(1)


def main():
    """Main CLI entry point."""
    product = input("Enter product name or reference: ")

    result = search_product_images(
        product_name=product,
        api_key=API_KEY,
        search_engine_id=SEARCH_ENGINE_ID,
        num_images=5,
    )

    if result.error:
        print(f"\n❌ Error: {result.error}")
        return

    print(f"\n--- Top Images for '{product}' ---")
    print(f"Found: {result.found_count} images")

    if result.blocked_count > 0:
        print(f"Blocked: {result.blocked_count} non-image or social media URLs")

    print()
    for i, img_url in enumerate(result.image_urls, 1):
        print(f"{i}. {img_url}")


if __name__ == "__main__":
    main()
