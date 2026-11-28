<?php
/**
 * Captures Playground's baseline state before Blueprint steps execute so Stage 2 materialized
 * export only extracts files, content, and options created or modified by the Blueprint.
 */

if ( ! defined( 'ABSPATH' ) && file_exists( '/wordpress/wp-load.php' ) ) {
    require_once '/wordpress/wp-load.php';
}

$mounted_prefixes = isset( $wpai_mounted_prefixes ) && is_array( $wpai_mounted_prefixes )
    ? $wpai_mounted_prefixes
    : array();
$snapshot_path = isset( $wpai_presnapshot_path ) && is_string( $wpai_presnapshot_path )
    ? $wpai_presnapshot_path
    : '/wpai-out/pre-snapshot.json';

$is_mounted = static function ( string $rel ) use ( $mounted_prefixes ): bool {
    foreach ( $mounted_prefixes as $prefix ) {
        if ( $rel === $prefix || str_starts_with( $rel, $prefix . '/' ) ) {
            return true;
        }
    }
    return false;
};

$files = array();
$wp_content_root = '/wordpress/wp-content';

$walk = static function ( string $dir, string $rel_dir ) use ( &$walk, &$files, $is_mounted ): void {
    $entries = @scandir( $dir );
    if ( ! is_array( $entries ) ) {
        return;
    }
    foreach ( $entries as $entry ) {
        if ( $entry === '.' || $entry === '..' ) {
            continue;
        }
        $rel = $rel_dir === '' ? $entry : ( $rel_dir . '/' . $entry );
        if ( $rel === 'database' || str_starts_with( $rel, 'database/' ) || $rel === 'db.php' ) {
            continue;
        }
        if ( $is_mounted( $rel ) ) {
            continue;
        }
        $full = $dir . '/' . $entry;
        if ( is_link( $full ) ) {
            continue;
        }
        if ( is_dir( $full ) ) {
            $walk( $full, $rel );
        } elseif ( is_file( $full ) ) {
            $hash = @hash_file( 'sha256', $full );
            if ( is_string( $hash ) ) {
                $files[ $rel ] = $hash;
            }
        }
    }
};

if ( is_dir( $wp_content_root ) ) {
    $walk( $wp_content_root, '' );
}

$wpai_fingerprint_post = static function ( $p ): ?string {
    if ( ! ( $p instanceof WP_Post ) ) {
        return null;
    }
    $pid = (int) $p->ID;
    $taxonomies = get_object_taxonomies( (string) $p->post_type, 'names' );
    $term_sigs = array();
    if ( is_array( $taxonomies ) && ! empty( $taxonomies ) ) {
        $terms = wp_get_object_terms( $pid, array_values( $taxonomies ), array( 'fields' => 'all' ) );
        if ( is_wp_error( $terms ) || ! is_array( $terms ) ) {
            return null;
        }
        foreach ( $terms as $t ) {
            if ( is_object( $t ) && isset( $t->taxonomy, $t->slug ) ) {
                $term_sigs[] = (string) $t->taxonomy . ':' . (string) $t->slug . ':' . (string) ( $t->name ?? '' );
            }
        }
        sort( $term_sigs, SORT_STRING );
    }

    $raw_meta = get_post_meta( $pid );
    if ( ! is_array( $raw_meta ) ) {
        return null;
    }
    ksort( $raw_meta, SORT_STRING );
    $meta_norm = array();
    foreach ( $raw_meta as $m_key => $m_vals ) {
        $meta_norm[ (string) $m_key ] = is_array( $m_vals )
            ? array_values( array_map( 'strval', $m_vals ) )
            : array( (string) $m_vals );
    }

    $comments = get_comments( array(
        'post_id' => $pid,
        'status'  => 'all',
        'orderby' => 'comment_ID',
        'order'   => 'ASC',
    ) );
    if ( ! is_array( $comments ) ) {
        return null;
    }
    $comment_sigs = array();
    foreach ( $comments as $c ) {
        if ( is_object( $c ) ) {
            $comment_sigs[] = array(
                (string) ( $c->comment_author ?? '' ),
                (string) ( $c->comment_author_email ?? '' ),
                (string) ( $c->comment_content ?? '' ),
                (string) ( $c->comment_approved ?? '' ),
                (string) ( $c->comment_type ?? '' ),
            );
        }
    }

    $payload = json_encode( array(
        'core'     => array(
            (string) $p->post_type,
            (string) $p->post_status,
            (string) $p->post_name,
            (string) $p->post_title,
            (string) $p->post_content,
            (string) $p->post_excerpt,
            (int) $p->post_parent,
            (int) $p->menu_order,
            (string) $p->post_author,
            (string) $p->comment_status,
            (string) $p->ping_status,
            (string) $p->post_password,
            (string) $p->post_date_gmt,
            function_exists( 'is_sticky' ) && is_sticky( $pid ) ? 1 : 0,
        ),
        'terms'    => $term_sigs,
        'meta'     => $meta_norm,
        'comments' => $comment_sigs,
    ), JSON_UNESCAPED_SLASHES );

    return is_string( $payload ) ? hash( 'sha256', $payload ) : null;
};

$posts = array();
$initial_posts = get_posts( array(
    'post_type'   => 'any',
    'post_status' => 'any',
    'numberposts' => -1,
) );
foreach ( $initial_posts as $p ) {
    $posts[ (string) $p->ID ] = array(
        'slug' => (string) $p->post_name,
        'type' => (string) $p->post_type,
        'hash' => $wpai_fingerprint_post( $p ),
    );
}

$tracked_options = array(
    'posts_per_page',
    'timezone_string',
    'date_format',
    'time_format',
    'start_of_week',
);
$options = array();
foreach ( $tracked_options as $opt_name ) {
    $options[ $opt_name ] = get_option( $opt_name, null );
}

$tables = array();
global $wpdb;
if ( isset( $wpdb ) && is_object( $wpdb ) ) {
    $sqlite_tables = @$wpdb->get_col( "SELECT name FROM sqlite_master WHERE type='table'" );
    $raw_tables = is_array( $sqlite_tables ) && ! empty( $sqlite_tables )
        ? $sqlite_tables
        : @$wpdb->get_col( 'SHOW TABLES' );
    if ( is_array( $raw_tables ) ) {
        foreach ( $raw_tables as $tbl ) {
            $tables[] = (string) $tbl;
        }
    }
}

$theme = wp_get_theme();
$snapshot = array(
    'files'             => $files,
    'posts'             => $posts,
    'options'           => $options,
    'tables'            => $tables,
    'active_stylesheet' => (string) $theme->get_stylesheet(),
);

$encoded_snapshot = json_encode( $snapshot, JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES );
if ( ! is_string( $encoded_snapshot ) || @file_put_contents( $snapshot_path, $encoded_snapshot ) === false ) {
    throw new \RuntimeException( 'Failed to write Playground baseline pre-snapshot to ' . $snapshot_path );
}
