# Commerce WordPress Playground Blueprint

Reproducible online store starter (**Northline Bike Parts**) packaged in two variants so AI coding agents get both fast offline-deterministic verification and full upstream WooCommerce compatibility.

## Variants

### 1. `blueprint.json` (Fast Deterministic Store — Default)

- Zero external plugin download flakiness; boots cleanly in WordPress Playground with SQLite.
- Installs `/wordpress/wp-content/mu-plugins/wpai-store.php`:
  - Registers `wpai_product` custom post type (`show_in_rest: true`, route `/wp/v2/wpai_product`).
  - Exposes structured product meta fields: `wpai_sku`, `wpai_price`, `wpai_stock_qty`, and `wpai_weight_kg`.
  - Registers `GET/POST /wp-json/wpai/v1/shipping-quote?weight_kg=<kg>` for tiered weight-based shipping quotes.
  - Registers WordPress 6.9+ Abilities API ability `wpai/list-products` (guarded with `function_exists()`).
- Publishes `Shop` (front page), `Catalog`, `Cart`, `Shipping`, and `Contact` pages, and seeds 4 stocked products with weights.

### 2. `blueprint.woocommerce.json` (Full Upstream WooCommerce)

- Installs and activates `woocommerce` and `weight-based-shipping-for-woocommerce` directly from WordPress.org, configures `kg` weight units and `USD` currency, and seeds 4 `WC_Product_Simple` products with SKU, managed stock quantities, and weights.


## FSE layout (P1.2)

- Block theme under `wp-content/themes/` (`theme.json`, templates, template parts; Navigation via `wp_navigation` + page-list).
- Reviewable mu-plugin under `wp-content/mu-plugins/` (referenced from `blueprint.json` via bundled resource, not inline JSON-escaped PHP).
- Starter content in `content.wxr` (`importWxr`); `runPHP` is limited to front-page options, navigation, role glue, and rewrite flush.
- Playground CLI needs `--blueprint-may-read-adjacent-files` (included in `wpai init` package scripts).

## Usage

```bash
# Automated functional verification with wpai (stages granular wp-content mounts + runs verify.json)
npx wpai-cli@latest verify blueprints/commerce

# Fast deterministic starter directly with @wp-playground/cli (mount theme & mu-plugins individually)
npx -y @wp-playground/cli@3.1.68 run-blueprint \
  --blueprint-may-read-adjacent-files \
  --blueprint=blueprints/commerce/blueprint.json \
  --mount=blueprints/commerce/wp-content/themes/northline:/wordpress/wp-content/themes/northline \
  --mount=blueprints/commerce/wp-content/mu-plugins:/wordpress/wp-content/mu-plugins

# Full WooCommerce + Weight Based Shipping variant (self-contained; requires wordpress.org network access)
npx -y @wp-playground/cli@3.1.68 run-blueprint --blueprint-may-read-adjacent-files --blueprint=blueprints/commerce/blueprint.woocommerce.json
```

## Verification Spec

See `verify.json` for automated checks covering pages, custom post type registration, minimum product count (`4`), REST routes (`/wp/v2/wpai_product`, `/wpai/v1/shipping-quote`), and Abilities API registration.
