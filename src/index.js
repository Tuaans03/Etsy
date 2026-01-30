const API_BASE = "https://openapi.etsy.com/v3/application";

const requiredEnv = (name) => {
  if (!process.env[name]) {
    throw new Error(`Missing required env var: ${name}`);
  }
  return process.env[name];
};

const buildHeaders = () => {
  const headers = {
    "x-api-key": requiredEnv("ETSY_API_KEY"),
  };

  if (process.env.ETSY_OAUTH_TOKEN) {
    headers.Authorization = `Bearer ${process.env.ETSY_OAUTH_TOKEN}`;
  }

  return headers;
};

const fetchJson = async (url) => {
  const response = await fetch(url, {
    headers: buildHeaders(),
  });

  if (!response.ok) {
    const message = await response.text();
    throw new Error(`Request failed: ${response.status} ${response.statusText} - ${message}`);
  }

  return response.json();
};

const getListing = (listingId) =>
  fetchJson(`${API_BASE}/listings/${listingId}`);

const getListingImages = (listingId) =>
  fetchJson(`${API_BASE}/listings/${listingId}/images`);

const getListingReviews = (listingId) =>
  fetchJson(`${API_BASE}/listings/${listingId}/reviews`);

const formatMoney = (price) => {
  if (!price) {
    return null;
  }

  const amount = Number(price.amount) / 100;
  return `${amount.toFixed(2)} ${price.currency_code}`;
};

const main = async () => {
  const listingId = process.argv[2];
  if (!listingId) {
    throw new Error("Please pass a listing_id. Example: node src/index.js 1234567890");
  }

  const [listing, images, reviews] = await Promise.all([
    getListing(listingId),
    getListingImages(listingId),
    getListingReviews(listingId),
  ]);

  const imageUrls = (images.results || []).map((image) => image.url_fullxfull);
  const reviewCount = reviews.count ?? (reviews.results || []).length;

  const output = {
    listing_id: listing.listing_id,
    title: listing.title,
    price: formatMoney(listing.price),
    quantity_available: listing.quantity,
    views: listing.views,
    favorites: listing.num_favorers,
    tags: listing.tags,
    review_count: reviewCount,
    image_urls: imageUrls,
    listing_url: listing.url,
  };

  console.log(JSON.stringify(output, null, 2));
};

main().catch((error) => {
  console.error(error.message);
  process.exit(1);
});
