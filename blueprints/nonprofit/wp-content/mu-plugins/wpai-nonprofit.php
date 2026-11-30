<?php
/**
 * Plugin Name: WPAI Nonprofit Essentials
 * Description: Events, donation pledges, volunteer signups, REST API endpoints, and WP 6.9+ Abilities API registration.
 */
if ( ! defined( 'ABSPATH' ) ) {
    exit;
}

add_action( 'init', function () {
    register_post_type( 'wpai_event', array(
        'labels'       => array( 'name' => 'Events', 'singular_name' => 'Event' ),
        'public'       => true,
        'show_in_rest' => true,
        'supports'     => array( 'title', 'editor', 'excerpt', 'custom-fields' ),
        'has_archive'  => true,
        'rewrite'      => array( 'slug' => 'events' ),
    ) );
    register_post_type( 'wpai_donation', array(
        'labels'       => array( 'name' => 'Donations', 'singular_name' => 'Donation' ),
        'public'       => false,
        'show_ui'      => true,
        'show_in_rest' => false,
        'supports'     => array( 'title', 'custom-fields' ),
    ) );
    register_post_type( 'wpai_volunteer', array(
        'labels'       => array( 'name' => 'Volunteers', 'singular_name' => 'Volunteer' ),
        'public'       => false,
        'show_ui'      => true,
        'show_in_rest' => false,
        'supports'     => array( 'title', 'custom-fields' ),
    ) );
} );

add_action( 'rest_api_init', function () {
    register_rest_route( 'wpai/v1', '/nonprofit-summary', array(
        'methods'             => 'GET',
        'permission_callback' => '__return_true',
        'callback'            => function () {
            $events = wp_count_posts( 'wpai_event' );
            return rest_ensure_response( array(
                'organization'    => get_bloginfo( 'name' ),
                'upcoming_events' => isset( $events->publish ) ? (int) $events->publish : 0,
            ) );
        },
    ) );
} );

add_action( 'wp_abilities_api_categories_init', function () {
    if ( function_exists( 'wp_register_ability_category' ) ) {
        wp_register_ability_category( 'wpai', array(
            'label'       => 'WPAI Nonprofit',
            'description' => 'Nonprofit events, donations, and volunteer abilities.',
        ) );
    }
} );

add_action( 'wp_abilities_api_init', function () {
    if ( function_exists( 'wp_register_ability' ) ) {
        wp_register_ability( 'wpai/get-nonprofit-summary', array(
            'label'               => 'Get Nonprofit Summary',
            'description'         => 'Returns organization name and published event count.',
            'category'            => 'wpai',
            'execute_callback'    => function () {
                $events = wp_count_posts( 'wpai_event' );
                return array(
                    'organization'    => get_bloginfo( 'name' ),
                    'upcoming_events' => isset( $events->publish ) ? (int) $events->publish : 0,
                );
            },
            'permission_callback' => '__return_true',
            'meta'                => array( 'annotations' => array( 'readonly' => true ) ),
        ) );
    }
} );
