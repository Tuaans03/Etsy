from __future__ import annotations

import json
from typing import Any
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup
from fastapi import FastAPI, HTTPException, Query


app = FastAPI(title="Etsy Product Scraper")


def _is_etsy_url(url: str) -> bool:
    try:
        parsed = urlparse(url)
    except ValueError:
        return False
    return parsed.scheme in {"http", "https"} and parsed.netloc.endswith("etsy.com")


def _iter_jsonld_nodes(data: Any) -> list[dict[str, Any]]:
    nodes: list[dict[str, Any]] = []
    if isinstance(data, dict):
        if "@graph" in data and isinstance(data["@graph"], list):
            for item in data["@graph"]:
                if isinstance(item, dict):
                    nodes.append(item)
        else:
            nodes.append(data)
    elif isinstance(data, list):
        for item in data:
            if isinstance(item, dict):
                nodes.append(item)
    return nodes


def _extract_product(nodes: list[dict[str, Any]]) -> dict[str, Any] | None:
    for node in nodes:
        node_type = node.get("@type")
        if isinstance(node_type, list):
            if "Product" in node_type:
                return node
        elif node_type == "Product":
            return node
    return None


def _normalize_offer(offer: dict[str, Any]) -> dict[str, Any]:
    return {
        "price": offer.get("price"),
        "price_currency": offer.get("priceCurrency"),
        "availability": offer.get("availability"),
        "url": offer.get("url"),
        "seller": offer.get("seller"),
    }


def _build_response(product: dict[str, Any] | None, jsonld: list[dict[str, Any]]) -> dict[str, Any]:
    if not product:
        return {
            "product": None,
            "offers": [],
            "all_jsonld": jsonld,
        }

    offers: list[dict[str, Any]] = []
    raw_offers = product.get("offers")
    if isinstance(raw_offers, list):
        offers = [_normalize_offer(offer) for offer in raw_offers if isinstance(offer, dict)]
    elif isinstance(raw_offers, dict):
        offers = [_normalize_offer(raw_offers)]

    return {
        "product": {
            "name": product.get("name"),
            "description": product.get("description"),
            "sku": product.get("sku"),
            "brand": product.get("brand"),
            "category": product.get("category"),
            "images": product.get("image"),
            "url": product.get("url"),
            "aggregate_rating": product.get("aggregateRating"),
        },
        "offers": offers,
        "raw_product_jsonld": product,
        "all_jsonld": jsonld,
    }


@app.get("/api/product")
async def get_product(url: str = Query(..., description="Etsy product URL")) -> dict[str, Any]:
    if not _is_etsy_url(url):
        raise HTTPException(status_code=400, detail="Invalid Etsy URL")

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/122.0.0.0 Safari/537.36"
        )
    }

    try:
        async with httpx.AsyncClient(timeout=20.0, headers=headers, follow_redirects=True) as client:
            response = await client.get(url)
            response.raise_for_status()
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"Failed to fetch Etsy page: {exc}") from exc

    soup = BeautifulSoup(response.text, "html.parser")
    jsonld_nodes: list[dict[str, Any]] = []
    for script in soup.find_all("script", type="application/ld+json"):
        if not script.string:
            continue
        try:
            data = json.loads(script.string)
        except json.JSONDecodeError:
            continue
        jsonld_nodes.extend(_iter_jsonld_nodes(data))

    product = _extract_product(jsonld_nodes)
    return _build_response(product, jsonld_nodes)


@app.get("/")
async def root() -> dict[str, str]:
    return {
        "message": "Use /api/product?url=<etsy_product_url> to fetch product details."
    }
