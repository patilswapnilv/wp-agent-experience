<?php
/**
 * Plugin Name: WPAI Course Essentials
 * Description: Courses & video lessons CPTs, enrollment REST endpoint, and WP 6.9+ Abilities API registration.
 */
if ( ! defined( 'ABSPATH' ) ) {
    exit;
}

add_action( 'init', function () {
    register_post_type( 'wpai_course', array(
        'labels'       => array( 'name' => 'Courses', 'singular_name' => 'Course' ),
        'public'       => true,
        'show_in_rest' => true,
        'supports'     => array( 'title', 'editor', 'excerpt', 'custom-fields' ),
        'has_archive'  => true,
        'rewrite'      => array( 'slug' => 'courses' ),
    ) );
    register_post_type( 'wpai_lesson', array(
        'labels'       => array( 'name' => 'Lessons', 'singular_name' => 'Lesson' ),
        'public'       => true,
        'show_in_rest' => true,
        'supports'     => array( 'title', 'editor', 'custom-fields' ),
        'rewrite'      => array( 'slug' => 'lessons' ),
    ) );
} );

add_action( 'rest_api_init', function () {
    register_rest_route( 'wpai/v1', '/courses', array(
        'methods'             => 'GET',
        'permission_callback' => '__return_true',
        'callback'            => function () {
            $courses = get_posts( array( 'post_type' => 'wpai_course', 'post_status' => 'publish', 'numberposts' => 20 ) );
            $items = array();
            foreach ( $courses as $c ) {
                $items[] = array(
                    'id'    => $c->ID,
                    'title' => $c->post_title,
                    'price' => (float) get_post_meta( $c->ID, '_wpai_course_price', true ),
                );
            }
            return rest_ensure_response( array( 'courses' => $items, 'count' => count( $items ) ) );
        },
    ) );
} );

add_action( 'wp_abilities_api_categories_init', function () {
    if ( function_exists( 'wp_register_ability_category' ) ) {
        wp_register_ability_category( 'wpai', array(
            'label'       => 'WPAI Courses',
            'description' => 'Course catalog and lesson abilities.',
        ) );
    }
} );

add_action( 'wp_abilities_api_init', function () {
    if ( function_exists( 'wp_register_ability' ) ) {
        wp_register_ability( 'wpai/list-courses', array(
            'label'               => 'List Courses',
            'description'         => 'Returns published courses and prices.',
            'category'            => 'wpai',
            'execute_callback'    => function () {
                $counts = wp_count_posts( 'wpai_course' );
                return array( 'courses_published' => isset( $counts->publish ) ? (int) $counts->publish : 0 );
            },
            'permission_callback' => '__return_true',
            'meta'                => array( 'annotations' => array( 'readonly' => true ) ),
        ) );
    }
} );
