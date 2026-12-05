#!/usr/bin/env python3
"""One-shot generator for P1.2 FSE-first blueprint rewrites. Safe to re-run."""

from __future__ import annotations

import html
import json
from pathlib import Path
from textwrap import dedent

ROOT = Path(__file__).resolve().parents[1] / "blueprints"


def esc(s: str) -> str:
    return html.escape(s, quote=False)


def theme_files(
    theme_dir: Path,
    *,
    name: str,
    slug: str,
    description: str,
    tags: str = "full-site-editing, block-themes",
    accent: str = "#9a3412",
    base: str = "#f7f4ef",
) -> None:
    theme_dir.mkdir(parents=True, exist_ok=True)
    (theme_dir / "style.css").write_text(
        dedent(
            f"""\
            /*
            Theme Name: {name}
            Theme URI: https://github.com/patilswapnilv/wp-agent-experience
            Author: WPAI
            Description: {description}
            Version: 1.0.0
            Requires at least: 6.4
            Tested up to: 6.9
            Requires PHP: 8.0
            Text Domain: {slug}
            Tags: {tags}
            */

            /* Minimal block theme — styles live in theme.json. */
            """
        ),
        encoding="utf-8",
    )

    (theme_dir / "theme.json").write_text(
        json.dumps(
            {
                "$schema": "https://schemas.wp.org/trunk/theme.json",
                "version": 3,
                "settings": {
                    "appearanceTools": True,
                    "layout": {"contentSize": "720px", "wideSize": "1100px"},
                    "color": {
                        "palette": [
                            {"slug": "base", "name": "Base", "color": base},
                            {"slug": "contrast", "name": "Contrast", "color": "#1c1917"},
                            {"slug": "accent", "name": "Accent", "color": accent},
                            {"slug": "muted", "name": "Muted", "color": "#78716c"},
                        ]
                    },
                    "typography": {
                        "fontFamilies": [
                            {
                                "slug": "system",
                                "name": "System Sans",
                                "fontFamily": "-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif",
                            }
                        ]
                    },
                    "useRootPaddingAwareAlignments": True,
                },
                "styles": {
                    "color": {
                        "background": "var(--wp--preset--color--base)",
                        "text": "var(--wp--preset--color--contrast)",
                    },
                    "typography": {
                        "fontFamily": "var(--wp--preset--font-family--system)",
                        "fontSize": "1.05rem",
                        "lineHeight": "1.65",
                    },
                    "elements": {
                        "link": {"color": {"text": "var(--wp--preset--color--accent)"}},
                        "heading": {"typography": {"fontWeight": "650", "lineHeight": "1.25"}},
                        "button": {
                            "color": {
                                "background": "var(--wp--preset--color--accent)",
                                "text": "#ffffff",
                            },
                            "border": {"radius": "4px"},
                        },
                    },
                    "spacing": {
                        "padding": {
                            "top": "0",
                            "right": "1.25rem",
                            "bottom": "0",
                            "left": "1.25rem",
                        }
                    },
                },
                "templateParts": [
                    {"name": "header", "title": "Header", "area": "header"},
                    {"name": "footer", "title": "Footer", "area": "footer"},
                ],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    (theme_dir / "functions.php").write_text(
        dedent(
            f"""\
            <?php
            /**
             * {name} theme bootstrap.
             *
             * @package {slug}
             */

            declare(strict_types=1);

            if ( ! defined( 'ABSPATH' ) ) {{
            	exit;
            }}

            add_action(
            	'after_setup_theme',
            	static function (): void {{
            		add_theme_support( 'wp-block-styles' );
            		add_editor_style( 'style.css' );
            		register_nav_menus(
            			array(
            				'primary' => __( 'Primary', '{slug}' ),
            			)
            		);
            	}}
            );
            """
        ),
        encoding="utf-8",
    )

    templates = theme_dir / "templates"
    parts = theme_dir / "parts"
    templates.mkdir(exist_ok=True)
    parts.mkdir(exist_ok=True)

    (parts / "header.html").write_text(
        dedent(
            """\
            <!-- wp:group {"tagName":"header","style":{"spacing":{"padding":{"top":"1.25rem","bottom":"1.25rem"}},"border":{"bottom":{"color":"var(--wp--preset--color--muted)","width":"1px"}}},"layout":{"type":"constrained"}} -->
            <header class="wp-block-group" style="border-bottom-color:var(--wp--preset--color--muted);border-bottom-width:1px;padding-top:1.25rem;padding-bottom:1.25rem">
            	<!-- wp:group {"layout":{"type":"flex","flexWrap":"wrap","justifyContent":"space-between"}} -->
            	<div class="wp-block-group">
            		<!-- wp:site-title {"level":0} /-->
            		<!-- wp:navigation {"overlayMenu":"never","layout":{"type":"flex","justifyContent":"right"}} -->
            			<!-- wp:page-list /-->
            		<!-- /wp:navigation -->
            	</div>
            	<!-- /wp:group -->
            </header>
            <!-- /wp:group -->
            """
        ),
        encoding="utf-8",
    )

    (parts / "footer.html").write_text(
        dedent(
            """\
            <!-- wp:group {"tagName":"footer","style":{"spacing":{"padding":{"top":"2rem","bottom":"2rem"}},"border":{"top":{"color":"var(--wp--preset--color--muted)","width":"1px"}}},"layout":{"type":"constrained"}} -->
            <footer class="wp-block-group" style="border-top-color:var(--wp--preset--color--muted);border-top-width:1px;padding-top:2rem;padding-bottom:2rem">
            	<!-- wp:paragraph {"textColor":"muted","fontSize":"small"} -->
            	<p class="has-muted-color has-text-color has-small-font-size">Built as a WordPress Playground FSE starter blueprint.</p>
            	<!-- /wp:paragraph -->
            </footer>
            <!-- /wp:group -->
            """
        ),
        encoding="utf-8",
    )

    page_tpl = dedent(
        """\
        <!-- wp:template-part {"slug":"header","area":"header"} /-->
        <!-- wp:group {"tagName":"main","style":{"spacing":{"padding":{"top":"2rem","bottom":"2rem"}}},"layout":{"type":"constrained"}} -->
        <main class="wp-block-group" style="padding-top:2rem;padding-bottom:2rem">
        	<!-- wp:post-title {"level":1} /-->
        	<!-- wp:post-content {"layout":{"type":"constrained"}} /-->
        </main>
        <!-- /wp:group -->
        <!-- wp:template-part {"slug":"footer","area":"footer"} /-->
        """
    )
    (templates / "page.html").write_text(page_tpl, encoding="utf-8")
    (templates / "home.html").write_text(page_tpl, encoding="utf-8")
    (templates / "front-page.html").write_text(page_tpl, encoding="utf-8")
    (templates / "single.html").write_text(
        dedent(
            """\
            <!-- wp:template-part {"slug":"header","area":"header"} /-->
            <!-- wp:group {"tagName":"main","style":{"spacing":{"padding":{"top":"2rem","bottom":"2rem"}}},"layout":{"type":"constrained"}} -->
            <main class="wp-block-group" style="padding-top:2rem;padding-bottom:2rem">
            	<!-- wp:post-title {"level":1} /-->
            	<!-- wp:post-date /-->
            	<!-- wp:post-content {"layout":{"type":"constrained"}} /-->
            </main>
            <!-- /wp:group -->
            <!-- wp:template-part {"slug":"footer","area":"footer"} /-->
            """
        ),
        encoding="utf-8",
    )
    (templates / "index.html").write_text(
        dedent(
            """\
            <!-- wp:template-part {"slug":"header","area":"header"} /-->
            <!-- wp:group {"tagName":"main","style":{"spacing":{"padding":{"top":"2rem","bottom":"2rem"}}},"layout":{"type":"constrained"}} -->
            <main class="wp-block-group" style="padding-top:2rem;padding-bottom:2rem">
            	<!-- wp:query {"queryId":1,"query":{"perPage":10,"pages":0,"offset":0,"postType":"post","order":"desc","orderBy":"date","author":"","search":"","exclude":[],"sticky":"","inherit":true}} -->
            	<div class="wp-block-query">
            		<!-- wp:post-template -->
            			<!-- wp:post-title {"isLink":true} /-->
            			<!-- wp:post-date /-->
            			<!-- wp:post-excerpt /-->
            		<!-- /wp:post-template -->
            	</div>
            	<!-- /wp:query -->
            </main>
            <!-- /wp:group -->
            <!-- wp:template-part {"slug":"footer","area":"footer"} /-->
            """
        ),
        encoding="utf-8",
    )


def wxr_item(
    *,
    post_id: int,
    title: str,
    slug: str,
    post_type: str,
    content: str,
    creator: str = "admin",
    status: str = "publish",
    categories: list[tuple[str, str, str]] | None = None,
    date: str = "2024-06-01 12:00:00",
    comment_status: str = "closed",
    meta: list[tuple[str, str]] | None = None,
) -> str:
    cats_xml = ""
    if categories:
        for domain, nicename, name in categories:
            cats_xml += (
                f'\n\t\t<category domain="{esc(domain)}" nicename="{esc(nicename)}">'
                f"<![CDATA[{name}]]></category>"
            )
    meta_xml = ""
    if meta:
        for key, value in meta:
            meta_xml += f"""
		<wp:postmeta>
			<wp:meta_key>{esc(key)}</wp:meta_key>
			<wp:meta_value><![CDATA[{value}]]></wp:meta_value>
		</wp:postmeta>"""
    return f"""
	<item>
		<title><![CDATA[{title}]]></title>
		<link>https://example.com/{slug}/</link>
		<pubDate>Sat, 01 Jun 2024 12:00:00 +0000</pubDate>
		<dc:creator><![CDATA[{creator}]]></dc:creator>
		<guid isPermaLink="false">https://example.com/?p={post_id}</guid>
		<description></description>
		<content:encoded><![CDATA[{content}]]></content:encoded>
		<excerpt:encoded><![CDATA[]]></excerpt:encoded>
		<wp:post_id>{post_id}</wp:post_id>
		<wp:post_date>{date}</wp:post_date>
		<wp:post_date_gmt>{date}</wp:post_date_gmt>
		<wp:post_modified>{date}</wp:post_modified>
		<wp:post_modified_gmt>{date}</wp:post_modified_gmt>
		<wp:comment_status>{comment_status}</wp:comment_status>
		<wp:ping_status>closed</wp:ping_status>
		<wp:post_name>{slug}</wp:post_name>
		<wp:status>{status}</wp:status>
		<wp:post_parent>0</wp:post_parent>
		<wp:menu_order>0</wp:menu_order>
		<wp:post_type>{post_type}</wp:post_type>
		<wp:post_password></wp:post_password>
		<wp:is_sticky>0</wp:is_sticky>{cats_xml}{meta_xml}
	</item>"""


def wxr_author(login: str, email: str, display: str, author_id: int) -> str:
    return f"""
	<wp:author>
		<wp:author_id>{author_id}</wp:author_id>
		<wp:author_login><![CDATA[{login}]]></wp:author_login>
		<wp:author_email><![CDATA[{email}]]></wp:author_email>
		<wp:author_display_name><![CDATA[{display}]]></wp:author_display_name>
		<wp:author_first_name><![CDATA[]]></wp:author_first_name>
		<wp:author_last_name><![CDATA[]]></wp:author_last_name>
	</wp:author>"""


def wxr_category(term_id: int, nicename: str, name: str) -> str:
    return f"""
	<wp:category>
		<wp:term_id>{term_id}</wp:term_id>
		<wp:category_nicename><![CDATA[{nicename}]]></wp:category_nicename>
		<wp:category_parent></wp:category_parent>
		<wp:cat_name><![CDATA[{name}]]></wp:cat_name>
	</wp:category>"""


def wrap_wxr(title: str, description: str, body: str) -> str:
    return f"""<?xml version="1.0" encoding="UTF-8" ?>
<!-- WordPress eXtended RSS for WPAI FSE blueprint starter content -->
<rss version="2.0"
	xmlns:excerpt="http://wordpress.org/export/1.2/excerpt/"
	xmlns:content="http://purl.org/rss/1.0/modules/content/"
	xmlns:wfw="http://wellformedweb.org/CommentAPI/"
	xmlns:dc="http://purl.org/dc/elements/1.1/"
	xmlns:wp="http://wordpress.org/export/1.2/">
<channel>
	<title>{esc(title)}</title>
	<link>https://example.com</link>
	<description>{esc(description)}</description>
	<pubDate>Sat, 01 Jun 2024 12:00:00 +0000</pubDate>
	<language>en-US</language>
	<wp:wxr_version>1.2</wp:wxr_version>
	<wp:base_site_url>https://example.com</wp:base_site_url>
	<wp:base_blog_url>https://example.com</wp:base_blog_url>
{body}
</channel>
</rss>
"""


def glue_php(front_slug: str, posts_slug: str | None = None, extra: str = "") -> str:
    posts_block = ""
    if posts_slug:
        posts_block = f"""
$posts = get_page_by_path( '{posts_slug}', OBJECT, 'page' );
if ( $posts ) {{
	update_option( 'page_for_posts', (int) $posts->ID );
}}
"""
    return f"""<?php
require '/wordpress/wp-load.php';

// Drop untouched default install posts so materialized content.wxr stays Blueprint-owned.
foreach ( array( 'hello-world' => 'post', 'sample-page' => 'page' ) as $slug => $type ) {{
	$boilerplate = get_page_by_path( $slug, OBJECT, $type );
	if ( $boilerplate ) {{
		wp_delete_post( (int) $boilerplate->ID, true );
	}}
}}

$front = get_page_by_path( '{front_slug}', OBJECT, 'page' );
if ( $front ) {{
	update_option( 'show_on_front', 'page' );
	update_option( 'page_on_front', (int) $front->ID );
}}
{posts_block}
{extra}
// Prefer wp_navigation CPT (block themes) over classic menus.
$nav_links = '';
$pages = get_pages( array( 'sort_column' => 'menu_order,post_title' ) );
foreach ( $pages as $page ) {{
	$nav_links .= sprintf(
		'<!-- wp:navigation-link {{"label":%s,"type":"page","id":%d,"url":%s,"kind":"post-type"}} /-->\\n',
		wp_json_encode( $page->post_title ),
		(int) $page->ID,
		wp_json_encode( get_permalink( $page ) )
	);
}}

$existing_nav = get_posts(
	array(
		'post_type'      => 'wp_navigation',
		'name'           => 'primary',
		'post_status'    => 'publish',
		'posts_per_page' => 1,
	)
);

$nav_post = array(
	'post_type'    => 'wp_navigation',
	'post_status'  => 'publish',
	'post_title'   => 'Primary',
	'post_name'    => 'primary',
	'post_content' => $nav_links,
);
if ( $existing_nav ) {{
	$nav_post['ID'] = (int) $existing_nav[0]->ID;
	wp_update_post( $nav_post, true );
}} else {{
	wp_insert_post( $nav_post, true );
}}

flush_rewrite_rules( true );
"""


def make_blueprint(
    *,
    blogname: str,
    blogdescription: str,
    permalink: str,
    theme_slug: str,
    mu_plugin: str,  # kept for call-site clarity / docs; mounted from disk
    glue_code: str,
    extra_options: dict | None = None,
) -> dict:
    options = {
        "blogname": blogname,
        "blogdescription": blogdescription,
        "permalink_structure": permalink,
    }
    if extra_options:
        options.update(extra_options)
    _ = mu_plugin  # shipped under wp-content/mu-plugins/; mounted at runtime
    return {
        "$schema": "https://playground.wordpress.net/blueprint-schema.json",
        "preferredVersions": {"php": "8.3", "wp": "latest"},
        "landingPage": "/",
        "login": True,
        "steps": [
            {"step": "setSiteOptions", "options": options},
            # MU-plugin + block theme live under sibling wp-content/. wpai verify/export
            # auto-mount them; scaffolded package.json scripts pass matching --mount flags.
            # Avoid installTheme/writeFile against the same mounted paths (Playground hangs).
            {
                "step": "activateTheme",
                "themeFolderName": theme_slug,
            },
            {
                "step": "importWxr",
                "file": {"resource": "bundled", "path": "/content.wxr"},
                "importUsers": True,
                "rewriteUrls": True,
            },
            {"step": "runPHP", "code": glue_code},
        ],
    }


def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def build_small_business() -> None:
    preset = ROOT / "small-business"
    theme_files(
        preset / "wp-content/themes/hearthstone",
        name="Hearthstone",
        slug="hearthstone",
        description="Minimal block theme for the Hearthstone Bakery small-business starter.",
        accent="#9a3412",
        base="#f7f4ef",
    )
    pages = [
        (
            2,
            "Home",
            "home",
            """<!-- wp:heading {"level":1} -->
<h1 class="wp-block-heading">Fresh Sourdough &amp; Morning Pastries</h1>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>Welcome to Hearthstone Bakery. Everything on our counter is mixed by hand, fermented slowly, and baked each morning on Market Street.</p>
<!-- /wp:paragraph -->

<!-- wp:heading {"level":2} -->
<h2 class="wp-block-heading">Hours &amp; Location</h2>
<!-- /wp:heading -->

<!-- wp:list -->
<ul class="wp-block-list">
<li>Tuesday to Friday: 7:00 AM - 5:00 PM</li>
<li>Saturday: 8:00 AM - 4:00 PM</li>
<li>Sunday: 8:00 AM - 2:00 PM (Closed Monday)</li>
</ul>
<!-- /wp:list -->""",
        ),
        (
            3,
            "Services",
            "services",
            """<!-- wp:heading {"level":1} -->
<h1 class="wp-block-heading">Our Services</h1>
<!-- /wp:heading -->

<!-- wp:heading {"level":2} -->
<h2 class="wp-block-heading">Daily Bake</h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Country sourdough loaves, seeded rye, cardamom knots, and laminated pastries baked every morning.</p>
<!-- /wp:paragraph -->

<!-- wp:heading {"level":2} -->
<h2 class="wp-block-heading">Custom Cakes &amp; Catering</h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Order celebration cakes or office pastry boxes with 48 hours notice via our Contact page.</p>
<!-- /wp:paragraph -->""",
        ),
        (
            4,
            "About",
            "about",
            """<!-- wp:heading {"level":1} -->
<h1 class="wp-block-heading">About Hearthstone Bakery</h1>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>Founded by neighborhood bakers passionate about regional stone-milled grains, we partner with local farms and dairy producers year-round.</p>
<!-- /wp:paragraph -->""",
        ),
        (
            5,
            "Contact",
            "contact",
            """<!-- wp:heading {"level":1} -->
<h1 class="wp-block-heading">Contact Us</h1>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>Visit us at 412 Market Street, Suite B, call (555) 014-8920, or email hello@hearthstonebakery.example for custom orders and catering inquiries.</p>
<!-- /wp:paragraph -->""",
        ),
        (
            6,
            "Updates",
            "updates",
            """<!-- wp:paragraph -->
<p>Seasonal bake schedules, holiday hours, and neighborhood announcements.</p>
<!-- /wp:paragraph -->""",
        ),
    ]
    items = "".join(
        wxr_item(post_id=i, title=t, slug=s, post_type="page", content=c) for i, t, s, c in pages
    )
    items += wxr_item(
        post_id=7,
        title="Autumn Pastry Menu Now Available",
        slug="autumn-pastry-menu",
        post_type="post",
        content="""<!-- wp:paragraph -->
<p>Roasted pear galettes, spiced pumpkin brioche, and maple pecan scones are now on the weekend counter.</p>
<!-- /wp:paragraph -->""",
    )
    (preset / "content.wxr").write_text(
        wrap_wxr("Hearthstone Bakery", "Neighborhood sourdough bakery", items),
        encoding="utf-8",
    )
    write_json(
        preset / "blueprint.json",
        make_blueprint(
            blogname="Hearthstone Bakery",
            blogdescription="Neighborhood sourdough bakery, pastries, and seasonal cafe updates",
            permalink="/%postname%/",
            theme_slug="hearthstone",
            mu_plugin="wpai-business.php",
            extra_options={
                "default_comment_status": "closed",
                "default_ping_status": "closed",
            },
            glue_code=glue_php("home", "updates"),
        ),
    )
    write_json(
        preset / "verify.json",
        {
            "blueprint": "small-business",
            "expected_blogname": "Hearthstone Bakery",
            "required_theme": "hearthstone",
            "required_front_page_slug": "home",
            "required_pages": ["home", "services", "about", "contact", "updates"],
            "required_rest_routes": ["/wp/v2/pages", "/wpai/v1/business-info"],
            "require_abilities_api": True,
            "required_abilities": ["wpai/get-business-info"],
            "required_mu_plugins": ["wpai-business.php"],
        },
    )
    print("small-business")


def build_publishing() -> None:
    preset = ROOT / "publishing"
    theme_files(
        preset / "wp-content/themes/rivertown",
        name="Rivertown",
        slug="rivertown",
        description="Minimal block theme for the Rivertown Dispatch publishing starter.",
        accent="#1d4ed8",
        base="#f8fafc",
    )
    body = ""
    body += wxr_author("maya_editor", "maya@rivertowndispatch.example", "Maya Lin", 2)
    body += wxr_author("david_author", "david@rivertowndispatch.example", "David Okafor", 3)
    body += wxr_author("priya_contributor", "priya@rivertowndispatch.example", "Priya Nair", 4)
    cats = [
        (2, "local-news", "Local News"),
        (3, "community", "Community"),
        (4, "culture", "Culture"),
        (5, "opinion", "Opinion"),
    ]
    for term_id, nicename, name in cats:
        body += wxr_category(term_id, nicename, name)
    articles = [
        (
            10,
            "Town Council Approves Phase Two of the Riverwalk Trail",
            "town-council-approves-riverwalk-trail",
            "maya_editor",
            "local-news",
            "Local News",
            "<!-- wp:paragraph -->\n<p>Council members voted 6-1 Tuesday evening to fund two new pedestrian bridges and solar lighting along the eastern riverbank.</p>\n<!-- /wp:paragraph -->",
        ),
        (
            11,
            "Saturday Farmers Market Adds Twelve Regional Growers",
            "saturday-farmers-market-expands-vendors",
            "david_author",
            "community",
            "Community",
            "<!-- wp:paragraph -->\n<p>Civic Square will host expanded stalls starting next weekend, featuring organic orchards, honey producers, and community seed swaps.</p>\n<!-- /wp:paragraph -->",
        ),
        (
            12,
            "Rivertown Civic Theater Announces Winter Playbill",
            "civic-theater-announces-winter-season",
            "david_author",
            "culture",
            "Culture",
            "<!-- wp:paragraph -->\n<p>Four local playwrights headline this winter's studio series, alongside Saturday youth improv workshops.</p>\n<!-- /wp:paragraph -->",
        ),
        (
            13,
            "Why Protected Bike Lanes Strengthen Downtown Foot Traffic",
            "why-protected-bike-lanes-matter-downtown",
            "priya_contributor",
            "opinion",
            "Opinion",
            "<!-- wp:paragraph -->\n<p>Making Main Street safe for families on bicycles brings steady weekday visits to independent shops and cafes.</p>\n<!-- /wp:paragraph -->",
        ),
    ]
    for post_id, title, slug, author, cat_slug, cat_name, content in articles:
        body += wxr_item(
            post_id=post_id,
            title=title,
            slug=slug,
            post_type="post",
            content=content,
            creator=author,
            categories=[("category", cat_slug, cat_name)],
            comment_status="open",
        )
    body += wxr_item(
        post_id=20,
        title="About",
        slug="about",
        post_type="page",
        content="""<!-- wp:heading {"level":1} --><h1 class="wp-block-heading">About Rivertown Dispatch</h1><!-- /wp:heading --><!-- wp:paragraph --><p>Rivertown Dispatch is an independent local publication written by resident reporters, photographers, and civic contributors.</p><!-- /wp:paragraph -->""",
    )
    body += wxr_item(
        post_id=21,
        title="Editorial Policy",
        slug="editorial-policy",
        post_type="page",
        content="""<!-- wp:heading {"level":1} --><h1 class="wp-block-heading">Editorial Policy &amp; Corrections</h1><!-- /wp:heading --><!-- wp:paragraph --><p>Every news story is fact-checked by an assigned editor before publication. Corrections are logged transparently at the top of each article.</p><!-- /wp:paragraph -->""",
    )
    (preset / "content.wxr").write_text(
        wrap_wxr("Rivertown Dispatch", "Independent local news", body), encoding="utf-8"
    )
    # Publishing has no static front page requirement in verify; still create nav.
    # Playground importWxr does not reliably create WXR authors; keep role/user glue in runPHP.
    glue = """<?php
require '/wordpress/wp-load.php';

foreach ( array( 'hello-world' => 'post', 'sample-page' => 'page' ) as $slug => $type ) {
	$boilerplate = get_page_by_path( $slug, OBJECT, $type );
	if ( $boilerplate ) {
		wp_delete_post( (int) $boilerplate->ID, true );
	}
}

update_option( 'show_on_front', 'posts' );

$user_defs = array(
	array(
		'login'        => 'maya_editor',
		'email'        => 'maya@rivertowndispatch.example',
		'display_name' => 'Maya Lin',
		'role'         => 'editor',
	),
	array(
		'login'        => 'david_author',
		'email'        => 'david@rivertowndispatch.example',
		'display_name' => 'David Okafor',
		'role'         => 'author',
	),
	array(
		'login'        => 'priya_contributor',
		'email'        => 'priya@rivertowndispatch.example',
		'display_name' => 'Priya Nair',
		'role'         => 'contributor',
	),
);

foreach ( $user_defs as $u ) {
	$existing_user = get_user_by( 'login', $u['login'] );
	if ( $existing_user ) {
		$existing_user->set_role( $u['role'] );
		continue;
	}
	$uid = wp_insert_user(
		array(
			'user_login'   => $u['login'],
			'user_pass'    => wp_generate_password( 24, true ),
			'user_email'   => $u['email'],
			'display_name' => $u['display_name'],
			'role'         => $u['role'],
		)
	);
	if ( is_wp_error( $uid ) ) {
		continue;
	}
}

// Playground importWxr often assigns posts to admin even when WXR creators are present.
// Remap known article slugs onto editorial logins so materialize + MariaDB parity keep authorship.
$author_by_slug = array(
	'town-council-approves-riverwalk-trail'   => 'maya_editor',
	'saturday-farmers-market-expands-vendors' => 'david_author',
	'civic-theater-announces-winter-season'   => 'david_author',
	'why-protected-bike-lanes-matter-downtown'=> 'priya_contributor',
);
foreach ( $author_by_slug as $slug => $login ) {
	$post = get_page_by_path( $slug, OBJECT, 'post' );
	$user = get_user_by( 'login', $login );
	if ( ! $post || ! $user ) {
		continue;
	}
	if ( (int) $post->post_author === (int) $user->ID ) {
		continue;
	}
	wp_update_post(
		array(
			'ID'          => (int) $post->ID,
			'post_author' => (int) $user->ID,
		),
		true
	);
}

$nav_links = '';
$pages = get_pages( array( 'sort_column' => 'menu_order,post_title' ) );
foreach ( $pages as $page ) {
	$nav_links .= sprintf(
		'<!-- wp:navigation-link {"label":%s,"type":"page","id":%d,"url":%s,"kind":"post-type"} /-->\\n',
		wp_json_encode( $page->post_title ),
		(int) $page->ID,
		wp_json_encode( get_permalink( $page ) )
	);
}
$existing_nav = get_posts(
	array(
		'post_type'      => 'wp_navigation',
		'name'           => 'primary',
		'post_status'    => 'publish',
		'posts_per_page' => 1,
	)
);
$nav_post = array(
	'post_type'    => 'wp_navigation',
	'post_status'  => 'publish',
	'post_title'   => 'Primary',
	'post_name'    => 'primary',
	'post_content' => $nav_links,
);
if ( $existing_nav ) {
	$nav_post['ID'] = (int) $existing_nav[0]->ID;
	wp_update_post( $nav_post, true );
} else {
	wp_insert_post( $nav_post, true );
}

flush_rewrite_rules( true );
"""
    write_json(
        preset / "blueprint.json",
        make_blueprint(
            blogname="Rivertown Dispatch",
            blogdescription="Independent local news, community stories, culture, and opinion",
            permalink="/%year%/%monthnum%/%postname%/",
            theme_slug="rivertown",
            mu_plugin="wpai-publishing.php",
            glue_code=glue,
        ),
    )
    write_json(
        preset / "verify.json",
        {
            "blueprint": "publishing",
            "expected_blogname": "Rivertown Dispatch",
            "required_theme": "rivertown",
            "required_pages": ["about", "editorial-policy"],
            "required_categories": ["local-news", "community", "culture", "opinion"],
            "required_users_min": 4,
            "required_posts_min": 4,
            "required_rest_routes": [
                "/wp/v2/posts",
                "/wp/v2/categories",
                "/wpai/v1/editorial-summary",
            ],
            "require_abilities_api": True,
            "required_abilities": ["wpai/editorial-summary"],
            "required_mu_plugins": ["wpai-publishing.php"],
        },
    )
    print("publishing")


def build_nonprofit() -> None:
    preset = ROOT / "nonprofit"
    theme_files(
        preset / "wp-content/themes/community-hub",
        name="Community Hub",
        slug="community-hub",
        description="Minimal block theme for the nonprofit community starter.",
        accent="#047857",
        base="#f0fdf4",
    )
    pages = [
        (
            2,
            "Home",
            "home",
            '<!-- wp:heading {"level":1} --><h1>Serving Our Community Together</h1><!-- /wp:heading --><!-- wp:paragraph --><p>Edit our mission, events, and impact stories directly in the WordPress Block Editor.</p><!-- /wp:paragraph -->',
        ),
        (
            3,
            "Events",
            "events",
            '<!-- wp:heading {"level":1} --><h1>Upcoming Community Events</h1><!-- /wp:heading -->',
        ),
        (
            4,
            "Donate",
            "donate",
            '<!-- wp:heading {"level":1} --><h1>Support Our Mission</h1><!-- /wp:heading --><!-- wp:paragraph --><p>Connect GiveWP or Stripe to accept one-time and recurring donations.</p><!-- /wp:paragraph -->',
        ),
        (
            5,
            "Volunteer",
            "volunteer",
            '<!-- wp:heading {"level":1} --><h1>Volunteer Signup</h1><!-- /wp:heading -->',
        ),
    ]
    items = "".join(
        wxr_item(post_id=i, title=t, slug=s, post_type="page", content=c) for i, t, s, c in pages
    )
    events = [
        (30, "Community Park Cleanup", "community-park-cleanup", "2026-12-06"),
        (31, "Annual Winter Fundraiser", "annual-winter-fundraiser", "2026-12-18"),
    ]
    for post_id, title, slug, date in events:
        items += wxr_item(
            post_id=post_id,
            title=title,
            slug=slug,
            post_type="wpai_event",
            content=f"<!-- wp:paragraph --><p>Join our volunteers for {title}.</p><!-- /wp:paragraph -->",
            meta=[("_wpai_event_date", date)],
        )
    (preset / "content.wxr").write_text(
        wrap_wxr("Community Nonprofit Starter", "Nonprofit community hub", items),
        encoding="utf-8",
    )
    write_json(
        preset / "blueprint.json",
        make_blueprint(
            blogname="Community Nonprofit Starter",
            blogdescription="Community events, donations, and volunteer coordination.",
            permalink="/%postname%/",
            theme_slug="community-hub",
            mu_plugin="wpai-nonprofit.php",
            glue_code=glue_php("home"),
        ),
    )
    write_json(
        preset / "verify.json",
        {
            "expected_blogname": "Community Nonprofit Starter",
            "required_theme": "community-hub",
            "required_front_page_slug": "home",
            "required_pages": ["home", "events", "donate", "volunteer"],
            "required_post_types": ["wpai_event"],
            "required_rest_routes": ["/wp/v2/types", "/wpai/v1/nonprofit-summary"],
            "require_abilities_api": True,
            "required_mu_plugins": ["wpai-nonprofit.php"],
        },
    )
    print("nonprofit")


def build_migration() -> None:
    preset = ROOT / "migration"
    theme_files(
        preset / "wp-content/themes/editable-classic",
        name="Editable Classic",
        slug="editable-classic",
        description="Minimal block theme representing a migrated editable site.",
        accent="#475569",
        base="#f8fafc",
    )
    pages = [
        (
            2,
            "Home",
            "home",
            '<!-- wp:heading {"level":1} --><h1>Now Visually Editable in WordPress</h1><!-- /wp:heading --><!-- wp:paragraph --><p>All migrated sections can be edited directly in the Block Editor without touching HTML files.</p><!-- /wp:paragraph -->',
        ),
        (
            3,
            "About",
            "about",
            '<!-- wp:heading {"level":1} --><h1>About Us</h1><!-- /wp:heading -->',
        ),
        (
            4,
            "Contact",
            "contact",
            '<!-- wp:heading {"level":1} --><h1>Contact</h1><!-- /wp:heading -->',
        ),
    ]
    items = "".join(
        wxr_item(post_id=i, title=t, slug=s, post_type="page", content=c) for i, t, s, c in pages
    )
    (preset / "content.wxr").write_text(
        wrap_wxr("Migrated Editable Site", "Post-migration editable WordPress site", items),
        encoding="utf-8",
    )
    write_json(
        preset / "blueprint.json",
        make_blueprint(
            blogname="Migrated Editable Site",
            blogdescription="Migrated from static HTML to WordPress Block Editor.",
            permalink="/%postname%/",
            theme_slug="editable-classic",
            mu_plugin="wpai-migration.php",
            glue_code=glue_php("home"),
        ),
    )
    write_json(
        preset / "verify.json",
        {
            "expected_blogname": "Migrated Editable Site",
            "required_theme": "editable-classic",
            "required_front_page_slug": "home",
            "required_pages": ["home", "about", "contact"],
            "required_rest_routes": ["/wp/v2/types", "/wpai/v1/migration-status"],
            "require_abilities_api": True,
            "required_mu_plugins": ["wpai-migration.php"],
        },
    )
    print("migration")


def build_commerce() -> None:
    preset = ROOT / "commerce"
    theme_files(
        preset / "wp-content/themes/northline",
        name="Northline",
        slug="northline",
        description="Minimal block theme for the Northline Bike Parts commerce starter.",
        accent="#0f766e",
        base="#f0fdfa",
    )
    pages = [
        (
            2,
            "Shop",
            "shop",
            '<!-- wp:heading {"level":1} --><h1 class="wp-block-heading">Northline Bike Parts</h1><!-- /wp:heading --><!-- wp:paragraph --><p>Browse stocked bicycle drivetrain, brake, and wheelset components with transparent weight-based shipping.</p><!-- /wp:paragraph -->',
        ),
        (
            3,
            "Catalog",
            "catalog",
            '<!-- wp:heading {"level":1} --><h1 class="wp-block-heading">Component Catalog</h1><!-- /wp:heading --><!-- wp:paragraph --><p>All catalog items expose live SKU, pricing, inventory count, and shipping weight via REST (/wp/v2/wpai_product).</p><!-- /wp:paragraph -->',
        ),
        (
            4,
            "Cart",
            "cart",
            '<!-- wp:heading {"level":1} --><h1 class="wp-block-heading">Your Cart</h1><!-- /wp:heading --><!-- wp:paragraph --><p>Review selected components and calculate tiered shipping rates by combined parcel weight.</p><!-- /wp:paragraph -->',
        ),
        (
            5,
            "Shipping",
            "shipping",
            '<!-- wp:heading {"level":1} --><h1 class="wp-block-heading">Weight-Based Shipping Rates</h1><!-- /wp:heading --><!-- wp:list --><ul class="wp-block-list"><li>Up to 0.5 kg: $5.95</li><li>0.51 kg to 2.0 kg: $9.95</li><li>2.01 kg to 5.0 kg: $16.50</li><li>Over 5.0 kg: $16.50 + $2.25/kg</li></ul><!-- /wp:list -->',
        ),
        (
            6,
            "Contact",
            "contact",
            '<!-- wp:heading {"level":1} --><h1 class="wp-block-heading">Workshop Support</h1><!-- /wp:heading --><!-- wp:paragraph --><p>Need fitment advice or wholesale inventory quotes? Email parts@northlinebikes.example.</p><!-- /wp:paragraph -->',
        ),
    ]
    products = [
        (
            20,
            "Alloy 11-Speed Cassette (11-42T)",
            "alloy-11-speed-cassette",
            "<!-- wp:paragraph --><p>Precision-machined 11-speed wide-range cassette suitable for gravel and trail drivetrains.</p><!-- /wp:paragraph -->",
            [("wpai_sku", "NL-CAS-1142"), ("wpai_price", "74"), ("wpai_stock_qty", "28"), ("wpai_weight_kg", "0.44")],
        ),
        (
            21,
            "Hydraulic Disc Brake Set (Front & Rear)",
            "hydraulic-disc-brake-set",
            "<!-- wp:paragraph --><p>Pre-bled 4-piston hydraulic brake kit with sintered metal pads and 180mm rotors.</p><!-- /wp:paragraph -->",
            [("wpai_sku", "NL-BRK-4P180"), ("wpai_price", "189"), ("wpai_stock_qty", "14"), ("wpai_weight_kg", "1.15")],
        ),
        (
            22,
            "700c Tubeless Gravel Wheelset",
            "tubeless-gravel-wheelset",
            "<!-- wp:paragraph --><p>24mm internal width alloy rim wheelset with sealed cartridge hubs and centerlock mounts.</p><!-- /wp:paragraph -->",
            [("wpai_sku", "NL-WHL-700G"), ("wpai_price", "349"), ("wpai_stock_qty", "7"), ("wpai_weight_kg", "2.35")],
        ),
        (
            23,
            "Pre-Waxed 11-Speed Chain (118 Links)",
            "waxed-11-speed-chain",
            "<!-- wp:paragraph --><p>Low-friction factory-waxed bicycle chain with reusable quick-link connector.</p><!-- /wp:paragraph -->",
            [("wpai_sku", "NL-CHN-11WX"), ("wpai_price", "36.5"), ("wpai_stock_qty", "64"), ("wpai_weight_kg", "0.27")],
        ),
    ]
    items = "".join(
        wxr_item(post_id=i, title=t, slug=s, post_type="page", content=c) for i, t, s, c in pages
    )
    for post_id, title, slug, content, meta in products:
        items += wxr_item(
            post_id=post_id,
            title=title,
            slug=slug,
            post_type="wpai_product",
            content=content,
            meta=meta,
        )
    (preset / "content.wxr").write_text(
        wrap_wxr("Northline Bike Parts", "Local bike parts shop", items), encoding="utf-8"
    )
    write_json(
        preset / "blueprint.json",
        make_blueprint(
            blogname="Northline Bike Parts",
            blogdescription="Precision bicycle components with live stock levels and weight-based shipping",
            permalink="/%postname%/",
            theme_slug="northline",
            mu_plugin="wpai-store.php",
            extra_options={"default_comment_status": "closed"},
            glue_code=glue_php("shop"),
        ),
    )
    write_json(
        preset / "verify.json",
        {
            "blueprint": "commerce",
            "expected_blogname": "Northline Bike Parts",
            "required_theme": "northline",
            "required_front_page_slug": "shop",
            "required_pages": ["shop", "shipping", "contact"],
            "required_post_types": ["wpai_product"],
            "required_posts_min": {"wpai_product": 4},
            "required_rest_routes": ["/wp/v2/wpai_product", "/wpai/v1/shipping-quote"],
            "require_abilities_api": True,
            "required_abilities": ["wpai/list-products"],
            "required_mu_plugins": ["wpai-store.php"],
        },
    )
    print("commerce")


def build_course() -> None:
    preset = ROOT / "course"
    theme_files(
        preset / "wp-content/themes/course-studio",
        name="Course Studio",
        slug="course-studio",
        description="Minimal block theme for the online course membership starter.",
        accent="#7c3aed",
        base="#faf5ff",
    )
    pages = [
        (
            2,
            "Home",
            "home",
            '<!-- wp:heading {"level":1} --><h1>Learn Online at Your Own Pace</h1><!-- /wp:heading -->',
        ),
        (
            3,
            "Courses",
            "courses",
            '<!-- wp:heading {"level":1} --><h1>Course Catalog</h1><!-- /wp:heading -->',
        ),
        (
            4,
            "My Courses",
            "my-courses",
            '<!-- wp:heading {"level":1} --><h1>Student Dashboard</h1><!-- /wp:heading -->',
        ),
        (
            5,
            "Contact",
            "contact",
            '<!-- wp:heading {"level":1} --><h1>Instructor Contact</h1><!-- /wp:heading -->',
        ),
    ]
    items = "".join(
        wxr_item(post_id=i, title=t, slug=s, post_type="page", content=c) for i, t, s, c in pages
    )
    items += wxr_item(
        post_id=40,
        title="Foundations Video Workshop",
        slug="foundations-video-workshop",
        post_type="wpai_course",
        content="<!-- wp:paragraph --><p>Step-by-step recorded video lessons with downloadable notes.</p><!-- /wp:paragraph -->",
        meta=[("_wpai_course_price", "79.00")],
    )
    items += wxr_item(
        post_id=41,
        title="Lesson 1: Free Preview & Setup",
        slug="lesson-1-free-preview-setup",
        post_type="wpai_lesson",
        content="<!-- wp:paragraph --><p>Embed Vimeo, Bunny Stream, or Mux video blocks directly in the Block Editor.</p><!-- /wp:paragraph -->",
    )
    (preset / "content.wxr").write_text(
        wrap_wxr("Online Course Studio", "Courses and lessons starter", items), encoding="utf-8"
    )
    write_json(
        preset / "blueprint.json",
        make_blueprint(
            blogname="Online Course Studio",
            blogdescription="Self-owned online video courses without SaaS lock-in.",
            permalink="/%postname%/",
            theme_slug="course-studio",
            mu_plugin="wpai-course.php",
            glue_code=glue_php("home"),
        ),
    )
    write_json(
        preset / "verify.json",
        {
            "expected_blogname": "Online Course Studio",
            "required_theme": "course-studio",
            "required_front_page_slug": "home",
            "required_pages": ["home", "courses", "my-courses", "contact"],
            "required_post_types": ["wpai_course", "wpai_lesson"],
            "required_rest_routes": ["/wp/v2/types", "/wpai/v1/courses"],
            "require_abilities_api": True,
            "required_mu_plugins": ["wpai-course.php"],
        },
    )
    print("course")


def main() -> None:
    build_small_business()
    build_publishing()
    build_nonprofit()
    build_migration()
    build_commerce()
    build_course()
    print("all presets generated")


if __name__ == "__main__":
    main()
