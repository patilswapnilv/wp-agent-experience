<?php
/**
 * Plugin Name: WPAI Migration Essentials
 * Description: Legacy .html -> clean URL 301 redirect support, REST status route, and WP 6.9+ Abilities API registration.
 */
if ( ! defined( 'ABSPATH' ) ) {
    exit;
}

add_action( 'template_redirect', function () {
    $uri = isset( $_SERVER['REQUEST_URI'] ) ? (string) $_SERVER['REQUEST_URI'] : '';
    $path = (string) wp_parse_url( $uri, PHP_URL_PATH );
    if ( preg_match( '#^/([a-z0-9_-]+)\.html$#i', $path, $m ) ) {
        $slug = strtolower( $m[1] );
        $target = ( $slug === 'index' ) ? home_url( '/' ) : home_url( '/' . $slug . '/' );
        wp_safe_redirect( $target, 301 );
        exit;
    }
} );

add_action( 'rest_api_init', function () {
    register_rest_route( 'wpai/v1', '/migration-status', array(
        'methods'             => 'GET',
        'permission_callback' => '__return_true',
        'callback'            => function () {
            $pages = wp_count_posts( 'page' );
            return rest_ensure_response( array(
                'site_name'         => get_bloginfo( 'name' ),
                'editable_pages'    => isset( $pages->publish ) ? (int) $pages->publish : 0,
                'legacy_redirects'  => true,
            ) );
        },
    ) );
} );

add_action( 'wp_abilities_api_categories_init', function () {
    if ( function_exists( 'wp_register_ability_category' ) ) {
        wp_register_ability_category( 'wpai', array(
            'label'       => 'WPAI Migration',
            'description' => 'Static-to-WordPress migration metadata abilities.',
        ) );
    }
} );

add_action( 'wp_abilities_api_init', function () {
    if ( function_exists( 'wp_register_ability' ) ) {
        wp_register_ability( 'wpai/get-migration-status', array(
            'label'               => 'Get Migration Status',
            'description'         => 'Returns editable page count and legacy .html redirect status.',
            'category'            => 'wpai',
            'execute_callback'    => function () {
                $pages = wp_count_posts( 'page' );
                return array(
                    'editable_pages'   => isset( $pages->publish ) ? (int) $pages->publish : 0,
                    'legacy_redirects' => true,
                );
            },
            'permission_callback' => '__return_true',
            'meta'                => array( 'annotations' => array( 'readonly' => true ) ),
        ) );
    }
} );
