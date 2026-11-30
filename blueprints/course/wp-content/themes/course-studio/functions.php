<?php
/**
 * Course Studio theme bootstrap.
 *
 * @package course-studio
 */

declare(strict_types=1);

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

add_action(
	'after_setup_theme',
	static function (): void {
		add_theme_support( 'wp-block-styles' );
		add_editor_style( 'style.css' );
		register_nav_menus(
			array(
				'primary' => __( 'Primary', 'course-studio' ),
			)
		);
	}
);
