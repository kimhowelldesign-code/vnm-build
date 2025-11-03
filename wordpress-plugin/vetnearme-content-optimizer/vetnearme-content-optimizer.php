<?php
/**
 * Plugin Name: VetNearMe Content Optimizer
 * Plugin URI: https://vetnearme.ai
 * Description: AI-powered content optimization system that reduces content generation costs by 85% through intelligent content reuse
 * Version: 1.0.0
 * Author: VetNearMe
 * Author URI: https://vetnearme.ai
 * License: GPL v2 or later
 * License URI: https://www.gnu.org/licenses/gpl-2.0.html
 * Text Domain: vnm-optimizer
 * Requires at least: 5.8
 * Requires PHP: 7.4
 */

// Prevent direct access
if (!defined('ABSPATH')) {
    exit;
}

// Define plugin constants
define('VNM_OPTIMIZER_VERSION', '1.0.0');
define('VNM_OPTIMIZER_PLUGIN_DIR', plugin_dir_path(__FILE__));
define('VNM_OPTIMIZER_PLUGIN_URL', plugin_dir_url(__FILE__));

/**
 * Main Plugin Class
 */
class VNM_Content_Optimizer {

    private static $instance = null;
    private $api_url;
    private $api_key;

    /**
     * Get singleton instance
     */
    public static function get_instance() {
        if (null === self::$instance) {
            self::$instance = new self();
        }
        return self::$instance;
    }

    /**
     * Constructor
     */
    private function __construct() {
        $this->api_url = get_option('vnm_api_url', 'http://localhost:8080');
        $this->api_key = get_option('vnm_api_key', '');

        // Initialize plugin
        add_action('init', array($this, 'init'));
        add_action('rest_api_init', array($this, 'register_rest_routes'));
        add_action('admin_menu', array($this, 'add_admin_menu'));
        add_action('admin_init', array($this, 'register_settings'));
        add_action('admin_enqueue_scripts', array($this, 'enqueue_admin_scripts'));

        // Content optimization hooks
        add_action('save_post', array($this, 'store_content'), 10, 2);
        add_action('before_delete_post', array($this, 'delete_content'));
    }

    /**
     * Initialize plugin
     */
    public function init() {
        // Plugin initialization
        load_plugin_textdomain('vnm-optimizer', false, dirname(plugin_basename(__FILE__)) . '/languages');
    }

    /**
     * Register REST API routes
     */
    public function register_rest_routes() {
        // Content optimization endpoint
        register_rest_route('vnm-optimizer/v1', '/optimize', array(
            'methods' => 'POST',
            'callback' => array($this, 'optimize_content'),
            'permission_callback' => array($this, 'check_api_permission'),
            'args' => array(
                'city' => array(
                    'required' => true,
                    'type' => 'string',
                    'sanitize_callback' => 'sanitize_text_field'
                ),
                'state' => array(
                    'required' => true,
                    'type' => 'string',
                    'sanitize_callback' => 'sanitize_text_field'
                ),
                'lat' => array(
                    'required' => true,
                    'type' => 'number'
                ),
                'lng' => array(
                    'required' => true,
                    'type' => 'number'
                ),
                'section' => array(
                    'required' => true,
                    'type' => 'string',
                    'sanitize_callback' => 'sanitize_text_field'
                ),
                'category' => array(
                    'required' => false,
                    'type' => 'string',
                    'sanitize_callback' => 'sanitize_text_field'
                )
            )
        ));

        // Stats endpoint
        register_rest_route('vnm-optimizer/v1', '/stats', array(
            'methods' => 'GET',
            'callback' => array($this, 'get_stats'),
            'permission_callback' => array($this, 'check_api_permission')
        ));

        // Test connection endpoint
        register_rest_route('vnm-optimizer/v1', '/test', array(
            'methods' => 'GET',
            'callback' => array($this, 'test_connection'),
            'permission_callback' => '__return_true'
        ));
    }

    /**
     * Check API permission
     */
    public function check_api_permission($request) {
        $api_key = $request->get_header('X-API-Key');
        $stored_key = get_option('vnm_make_api_key', '');

        // In development mode, allow without key
        if (empty($stored_key)) {
            return true;
        }

        return $api_key === $stored_key;
    }

    /**
     * Optimize content endpoint
     */
    public function optimize_content($request) {
        $params = $request->get_params();

        try {
            // Call location profile API
            $location_response = $this->call_api('/location/profile', array(
                'city' => $params['city'],
                'state' => $params['state'],
                'lat' => floatval($params['lat']),
                'lng' => floatval($params['lng'])
            ));

            if (is_wp_error($location_response)) {
                return new WP_Error('api_error', $location_response->get_error_message(), array('status' => 500));
            }

            // Call content search API
            $search_response = $this->call_api('/content/search', array(
                'location' => array(
                    'city' => $params['city'],
                    'state' => $params['state'],
                    'lat' => floatval($params['lat']),
                    'lng' => floatval($params['lng'])
                ),
                'section' => $params['section'],
                'category' => $params['category'] ?? null,
                'limit' => 10
            ));

            if (is_wp_error($search_response)) {
                return new WP_Error('api_error', $search_response->get_error_message(), array('status' => 500));
            }

            // Log the decision
            $this->log_strategy_decision($params, $search_response);

            // Return optimization result
            return rest_ensure_response(array(
                'success' => true,
                'location_profile' => $location_response,
                'content_match' => $search_response,
                'recommendation' => $this->generate_recommendation($search_response)
            ));

        } catch (Exception $e) {
            return new WP_Error('exception', $e->getMessage(), array('status' => 500));
        }
    }

    /**
     * Get statistics
     */
    public function get_stats($request) {
        $stats_response = $this->call_api('/stats', array(), 'GET');

        if (is_wp_error($stats_response)) {
            return $stats_response;
        }

        // Add WordPress-specific stats
        $wp_stats = array(
            'total_posts' => wp_count_posts('post')->publish,
            'total_pages' => wp_count_posts('page')->publish,
            'plugin_version' => VNM_OPTIMIZER_VERSION
        );

        return rest_ensure_response(array_merge($stats_response, $wp_stats));
    }

    /**
     * Test API connection
     */
    public function test_connection($request) {
        $health_response = $this->call_api('/health', array(), 'GET');

        if (is_wp_error($health_response)) {
            return rest_ensure_response(array(
                'connected' => false,
                'error' => $health_response->get_error_message()
            ));
        }

        return rest_ensure_response(array(
            'connected' => true,
            'api_status' => $health_response
        ));
    }

    /**
     * Call external API
     */
    private function call_api($endpoint, $body = array(), $method = 'POST') {
        $url = trailingslashit($this->api_url) . ltrim($endpoint, '/');

        $args = array(
            'method' => $method,
            'headers' => array(
                'Content-Type' => 'application/json'
            ),
            'timeout' => 30
        );

        if (!empty($body)) {
            $args['body'] = json_encode($body);
        }

        $response = wp_remote_request($url, $args);

        if (is_wp_error($response)) {
            return $response;
        }

        $status_code = wp_remote_retrieve_response_code($response);
        $body = wp_remote_retrieve_body($response);

        if ($status_code !== 200) {
            return new WP_Error('api_error', 'API returned status code: ' . $status_code);
        }

        $data = json_decode($body, true);

        if (json_last_error() !== JSON_ERROR_NONE) {
            return new WP_Error('json_error', 'Invalid JSON response from API');
        }

        return $data;
    }

    /**
     * Generate recommendation text
     */
    private function generate_recommendation($search_response) {
        $strategy = $search_response['strategy'] ?? 'generate_new';
        $recommendation = $search_response['recommendation'] ?? '';

        $recommendations = array(
            'reuse_existing' => array(
                'action' => 'Reuse existing content',
                'cost_saved' => 5.00,
                'description' => $recommendation
            ),
            'localize_content' => array(
                'action' => 'Localize existing content',
                'cost_saved' => 4.00,
                'description' => $recommendation
            ),
            'generate_new' => array(
                'action' => 'Generate new content',
                'cost_saved' => 0.00,
                'description' => $recommendation
            )
        );

        return $recommendations[$strategy] ?? $recommendations['generate_new'];
    }

    /**
     * Log strategy decision
     */
    private function log_strategy_decision($params, $search_response) {
        global $wpdb;

        $table_name = $wpdb->prefix . 'vnm_strategy_log';

        $wpdb->insert($table_name, array(
            'city' => $params['city'],
            'state' => $params['state'],
            'section' => $params['section'],
            'category' => $params['category'] ?? '',
            'strategy' => $search_response['strategy'] ?? 'generate_new',
            'similarity_score' => isset($search_response['results'][0]) ? $search_response['results'][0]['similarity'] : 0,
            'created_at' => current_time('mysql')
        ));
    }

    /**
     * Store content after post save
     */
    public function store_content($post_id, $post) {
        // Skip autosave
        if (defined('DOING_AUTOSAVE') && DOING_AUTOSAVE) {
            return;
        }

        // Only for published posts
        if ($post->post_status !== 'publish') {
            return;
        }

        // Skip revisions
        if (wp_is_post_revision($post_id)) {
            return;
        }

        // Get post categories
        $categories = wp_get_post_categories($post_id, array('fields' => 'names'));

        // Store in vector database
        $this->call_api('/content/store', array(
            'post_id' => strval($post_id),
            'title' => $post->post_title,
            'content' => wp_strip_all_tags($post->post_content),
            'category' => !empty($categories) ? $categories[0] : 'general',
            'climate_zones' => $this->extract_climate_zones_from_title($post->post_title),
            'cities_used' => $this->extract_cities_from_title($post->post_title)
        ));
    }

    /**
     * Delete content when post is deleted
     */
    public function delete_content($post_id) {
        // Skip if not a post
        if (get_post_type($post_id) !== 'post') {
            return;
        }

        // Delete from vector database via API
        $url = trailingslashit($this->api_url) . 'content/' . $post_id;

        $args = array(
            'method' => 'DELETE',
            'headers' => array(
                'Content-Type' => 'application/json'
            ),
            'timeout' => 10
        );

        $response = wp_remote_request($url, $args);

        if (!is_wp_error($response)) {
            error_log("VNM Optimizer: Deleted post {$post_id} from vector database");
        } else {
            error_log("VNM Optimizer: Error deleting post {$post_id}: " . $response->get_error_message());
        }
    }

    /**
     * Extract climate zones from title
     */
    private function extract_climate_zones_from_title($title) {
        // Simple extraction - could be enhanced
        $zones = array();

        $zone_keywords = array(
            'humid subtropical' => array('florida', 'tampa', 'orlando', 'miami', 'georgia', 'atlanta'),
            'hot desert' => array('arizona', 'phoenix', 'las vegas', 'nevada'),
            'continental' => array('boise', 'idaho', 'madison', 'wisconsin', 'denver', 'colorado')
        );

        $title_lower = strtolower($title);

        foreach ($zone_keywords as $zone => $keywords) {
            foreach ($keywords as $keyword) {
                if (strpos($title_lower, $keyword) !== false) {
                    $zones[] = $zone;
                    break;
                }
            }
        }

        return array_unique($zones);
    }

    /**
     * Extract cities from title
     */
    private function extract_cities_from_title($title) {
        $cities = array();
        $known_cities = array('Tampa', 'Orlando', 'Miami', 'Boise', 'Madison', 'Phoenix', 'Atlanta', 'Jacksonville');

        foreach ($known_cities as $city) {
            if (stripos($title, $city) !== false) {
                $cities[] = $city;
            }
        }

        return $cities;
    }

    /**
     * Add admin menu
     */
    public function add_admin_menu() {
        add_menu_page(
            'VNM Content Optimizer',
            'VNM Optimizer',
            'manage_options',
            'vnm-optimizer',
            array($this, 'render_admin_page'),
            'dashicons-chart-line',
            30
        );

        add_submenu_page(
            'vnm-optimizer',
            'Settings',
            'Settings',
            'manage_options',
            'vnm-optimizer-settings',
            array($this, 'render_settings_page')
        );
    }

    /**
     * Register settings
     */
    public function register_settings() {
        register_setting('vnm_optimizer_settings', 'vnm_api_url');
        register_setting('vnm_optimizer_settings', 'vnm_api_key');
        register_setting('vnm_optimizer_settings', 'vnm_make_api_key');
        register_setting('vnm_optimizer_settings', 'vnm_reuse_threshold');
        register_setting('vnm_optimizer_settings', 'vnm_localize_threshold');
        register_setting('vnm_optimizer_settings', 'vnm_auto_store_content');
    }

    /**
     * Enqueue admin scripts
     */
    public function enqueue_admin_scripts($hook) {
        if (strpos($hook, 'vnm-optimizer') === false) {
            return;
        }

        wp_enqueue_style('vnm-optimizer-admin', VNM_OPTIMIZER_PLUGIN_URL . 'assets/admin.css', array(), VNM_OPTIMIZER_VERSION);
        wp_enqueue_script('vnm-optimizer-admin', VNM_OPTIMIZER_PLUGIN_URL . 'assets/admin.js', array('jquery'), VNM_OPTIMIZER_VERSION, true);

        wp_localize_script('vnm-optimizer-admin', 'vnmOptimizer', array(
            'ajaxUrl' => admin_url('admin-ajax.php'),
            'restUrl' => rest_url('vnm-optimizer/v1'),
            'nonce' => wp_create_nonce('wp_rest')
        ));
    }

    /**
     * Render admin page
     */
    public function render_admin_page() {
        ?>
        <div class="wrap vnm-optimizer-admin">
            <h1><?php echo esc_html(get_admin_page_title()); ?></h1>

            <div class="vnm-dashboard">
                <div class="vnm-stats-grid">
                    <div class="vnm-stat-card">
                        <h3>Content Reuse Rate</h3>
                        <div class="vnm-stat-value" id="vnm-reuse-rate">Loading...</div>
                        <p class="vnm-stat-desc">Percentage of content reused</p>
                    </div>

                    <div class="vnm-stat-card">
                        <h3>Cost Savings</h3>
                        <div class="vnm-stat-value" id="vnm-cost-saved">Loading...</div>
                        <p class="vnm-stat-desc">Total monthly savings</p>
                    </div>

                    <div class="vnm-stat-card">
                        <h3>Total Content</h3>
                        <div class="vnm-stat-value" id="vnm-total-content">Loading...</div>
                        <p class="vnm-stat-desc">Content items in database</p>
                    </div>

                    <div class="vnm-stat-card">
                        <h3>Avg Similarity</h3>
                        <div class="vnm-stat-value" id="vnm-avg-similarity">Loading...</div>
                        <p class="vnm-stat-desc">Average match quality</p>
                    </div>
                </div>

                <div class="vnm-connection-status">
                    <h2>API Connection Status</h2>
                    <button type="button" class="button button-primary" id="vnm-test-connection">
                        Test Connection
                    </button>
                    <div id="vnm-connection-result"></div>
                </div>
            </div>
        </div>
        <?php
    }

    /**
     * Render settings page
     */
    public function render_settings_page() {
        ?>
        <div class="wrap">
            <h1><?php echo esc_html(get_admin_page_title()); ?></h1>

            <form method="post" action="options.php">
                <?php settings_fields('vnm_optimizer_settings'); ?>

                <table class="form-table">
                    <tr>
                        <th scope="row">
                            <label for="vnm_api_url">API Endpoint URL</label>
                        </th>
                        <td>
                            <input type="url"
                                   id="vnm_api_url"
                                   name="vnm_api_url"
                                   value="<?php echo esc_attr(get_option('vnm_api_url', 'http://localhost:8080')); ?>"
                                   class="regular-text" />
                            <p class="description">The URL of your VetNearMe Content API</p>
                        </td>
                    </tr>

                    <tr>
                        <th scope="row">
                            <label for="vnm_make_api_key">Make.com API Key</label>
                        </th>
                        <td>
                            <input type="text"
                                   id="vnm_make_api_key"
                                   name="vnm_make_api_key"
                                   value="<?php echo esc_attr(get_option('vnm_make_api_key', '')); ?>"
                                   class="regular-text" />
                            <p class="description">API key for Make.com authentication</p>
                        </td>
                    </tr>

                    <tr>
                        <th scope="row">
                            <label for="vnm_reuse_threshold">Reuse Threshold</label>
                        </th>
                        <td>
                            <input type="number"
                                   id="vnm_reuse_threshold"
                                   name="vnm_reuse_threshold"
                                   value="<?php echo esc_attr(get_option('vnm_reuse_threshold', '0.85')); ?>"
                                   min="0"
                                   max="1"
                                   step="0.01"
                                   class="small-text" />
                            <p class="description">Similarity threshold for reusing content (default: 0.85)</p>
                        </td>
                    </tr>

                    <tr>
                        <th scope="row">
                            <label for="vnm_localize_threshold">Localize Threshold</label>
                        </th>
                        <td>
                            <input type="number"
                                   id="vnm_localize_threshold"
                                   name="vnm_localize_threshold"
                                   value="<?php echo esc_attr(get_option('vnm_localize_threshold', '0.60')); ?>"
                                   min="0"
                                   max="1"
                                   step="0.01"
                                   class="small-text" />
                            <p class="description">Similarity threshold for localizing content (default: 0.60)</p>
                        </td>
                    </tr>

                    <tr>
                        <th scope="row">
                            <label for="vnm_auto_store_content">Auto-Store Content</label>
                        </th>
                        <td>
                            <label>
                                <input type="checkbox"
                                       id="vnm_auto_store_content"
                                       name="vnm_auto_store_content"
                                       value="1"
                                       <?php checked(get_option('vnm_auto_store_content', '1'), '1'); ?> />
                                Automatically store published posts in vector database
                            </label>
                        </td>
                    </tr>
                </table>

                <?php submit_button(); ?>
            </form>
        </div>
        <?php
    }

    /**
     * Plugin activation
     */
    public static function activate() {
        global $wpdb;

        $table_name = $wpdb->prefix . 'vnm_strategy_log';

        $charset_collate = $wpdb->get_charset_collate();

        $sql = "CREATE TABLE IF NOT EXISTS $table_name (
            id bigint(20) NOT NULL AUTO_INCREMENT,
            city varchar(100) NOT NULL,
            state varchar(2) NOT NULL,
            section varchar(100) NOT NULL,
            category varchar(100),
            strategy varchar(50) NOT NULL,
            similarity_score decimal(5,4),
            created_at datetime DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY  (id),
            KEY city_state (city,state),
            KEY strategy (strategy),
            KEY created_at (created_at)
        ) $charset_collate;";

        require_once(ABSPATH . 'wp-admin/includes/upgrade.php');
        dbDelta($sql);

        // Set default options
        add_option('vnm_api_url', 'http://localhost:8080');
        add_option('vnm_reuse_threshold', '0.85');
        add_option('vnm_localize_threshold', '0.60');
        add_option('vnm_auto_store_content', '1');
    }

    /**
     * Plugin deactivation
     */
    public static function deactivate() {
        // Cleanup if needed
    }
}

// Initialize plugin
function vnm_optimizer_init() {
    return VNM_Content_Optimizer::get_instance();
}
add_action('plugins_loaded', 'vnm_optimizer_init');

// Register activation/deactivation hooks
register_activation_hook(__FILE__, array('VNM_Content_Optimizer', 'activate'));
register_deactivation_hook(__FILE__, array('VNM_Content_Optimizer', 'deactivate'));
