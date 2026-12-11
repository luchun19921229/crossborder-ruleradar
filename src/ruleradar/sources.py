"""Verified live official feeds for cross-border e-commerce, payments, and security."""

from __future__ import annotations

from ruleradar.models import FeedSource


DEFAULT_SOURCES: list[FeedSource] = [
    FeedSource(
        id="shopify_dev",
        name="Shopify Developer Changelog",
        platform="Shopify",
        category="API / App",
        url="https://shopify.dev/changelog/feed.xml",
    ),
    FeedSource(
        id="shopify_merchant",
        name="Shopify Merchant Changelog",
        platform="Shopify",
        category="Merchant / Storefront",
        url="https://changelog.shopify.com/feed.xml",
    ),
    FeedSource(
        id="stripe_blog",
        name="Stripe Product & Engineering Updates",
        platform="Stripe",
        category="Payments / Checkout",
        url="https://stripe.com/blog/feed.rss",
    ),
    FeedSource(
        id="paypal_status",
        name="PayPal Global Checkout & API Status",
        platform="PayPal",
        category="Payments / Incidents",
        url="https://www.paypal-status.com/feed/rss",
    ),
    FeedSource(
        id="woocommerce_dev",
        name="WooCommerce Developer Advisories",
        platform="WooCommerce",
        category="Open-Source Store / Security",
        url="https://developer.woocommerce.com/feed/",
    ),
    FeedSource(
        id="wordpress_news",
        name="WordPress Core & Security Releases",
        platform="WordPress",
        category="CMS / Security",
        url="https://wordpress.org/news/feed/",
    ),
    FeedSource(
        id="amazon_sp_api",
        name="Amazon Selling Partner API Releases",
        platform="Amazon SP-API",
        category="Marketplace API",
        url="https://github.com/amzn/selling-partner-api-models/releases.atom",
    ),
    FeedSource(
        id="shopify_app_js",
        name="Shopify App SDK Releases",
        platform="Shopify",
        category="SDK / Auth",
        url="https://github.com/Shopify/shopify-app-js/releases.atom",
    ),
    FeedSource(
        id="cloudflare_blog",
        name="Cloudflare Security, WAF & Bot Updates",
        platform="Cloudflare",
        category="CDN / Bot & Security",
        url="https://blog.cloudflare.com/rss/",
    ),
]
