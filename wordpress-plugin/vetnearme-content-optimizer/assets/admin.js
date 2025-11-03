/**
 * VetNearMe Content Optimizer - Admin Scripts
 * Version: 1.0.0
 */

(function($) {
    'use strict';

    const VNMOptimizer = {

        /**
         * Initialize
         */
        init: function() {
            this.loadStats();
            this.bindEvents();
        },

        /**
         * Bind events
         */
        bindEvents: function() {
            // Test connection button
            $('#vnm-test-connection').on('click', this.testConnection.bind(this));

            // Refresh stats every 30 seconds
            setInterval(this.loadStats.bind(this), 30000);
        },

        /**
         * Load statistics
         */
        loadStats: function() {
            $.ajax({
                url: vnmOptimizer.restUrl + '/stats',
                method: 'GET',
                beforeSend: function(xhr) {
                    xhr.setRequestHeader('X-WP-Nonce', vnmOptimizer.nonce);
                },
                success: function(response) {
                    VNMOptimizer.updateStats(response);
                },
                error: function(xhr, status, error) {
                    console.error('Error loading stats:', error);
                    VNMOptimizer.setStatsLoading(false);
                }
            });
        },

        /**
         * Update stats display
         */
        updateStats: function(data) {
            // Reuse rate
            const reuseRate = data.reuse_rate || 0;
            $('#vnm-reuse-rate')
                .text(reuseRate.toFixed(1) + '%')
                .toggleClass('positive', reuseRate > 70)
                .toggleClass('negative', reuseRate < 50);

            // Cost saved
            const costSaved = data.total_cost_saved || 0;
            $('#vnm-cost-saved')
                .text('$' + costSaved.toFixed(2))
                .addClass('positive');

            // Total content
            const totalContent = data.total_content || 0;
            $('#vnm-total-content')
                .text(totalContent.toLocaleString());

            // Average similarity
            const avgSimilarity = data.avg_similarity_score || 0;
            $('#vnm-avg-similarity')
                .text((avgSimilarity * 100).toFixed(1) + '%')
                .toggleClass('positive', avgSimilarity > 0.7)
                .toggleClass('negative', avgSimilarity < 0.5);

            VNMOptimizer.setStatsLoading(false);
        },

        /**
         * Set stats loading state
         */
        setStatsLoading: function(loading) {
            if (loading) {
                $('.vnm-stat-value').text('Loading...');
            }
        },

        /**
         * Test API connection
         */
        testConnection: function(e) {
            e.preventDefault();

            const button = $('#vnm-test-connection');
            const result = $('#vnm-connection-result');

            // Set loading state
            button.prop('disabled', true).text('Testing...');
            result.removeClass('success error').addClass('loading')
                  .html('<span class="vnm-loading"></span> Connecting to API...');

            $.ajax({
                url: vnmOptimizer.restUrl + '/test',
                method: 'GET',
                beforeSend: function(xhr) {
                    xhr.setRequestHeader('X-WP-Nonce', vnmOptimizer.nonce);
                },
                success: function(response) {
                    if (response.connected) {
                        result.removeClass('loading').addClass('success')
                              .html('<strong>✓ Connected!</strong><br>' +
                                    'API Status: ' + response.api_status.status + '<br>' +
                                    'Service: ' + response.api_status.service + '<br>' +
                                    'Version: ' + response.api_status.version);

                        VNMOptimizer.showNotification('Successfully connected to API!', 'success');
                    } else {
                        result.removeClass('loading').addClass('error')
                              .html('<strong>✗ Connection Failed</strong><br>' +
                                    'Error: ' + (response.error || 'Unknown error'));

                        VNMOptimizer.showNotification('Failed to connect to API', 'error');
                    }
                },
                error: function(xhr, status, error) {
                    result.removeClass('loading').addClass('error')
                          .html('<strong>✗ Connection Failed</strong><br>' +
                                'Error: ' + error);

                    VNMOptimizer.showNotification('API connection error', 'error');
                },
                complete: function() {
                    button.prop('disabled', false).text('Test Connection');
                }
            });
        },

        /**
         * Show notification
         */
        showNotification: function(message, type) {
            type = type || 'info';

            const notification = $('<div class="vnm-notification ' + type + '">')
                .html(message + '<button class="vnm-notification-close">&times;</button>');

            $('body').append(notification);

            // Close button
            notification.find('.vnm-notification-close').on('click', function() {
                notification.fadeOut(function() {
                    $(this).remove();
                });
            });

            // Auto-close after 5 seconds
            setTimeout(function() {
                notification.fadeOut(function() {
                    $(this).remove();
                });
            }, 5000);
        },

        /**
         * Format similarity score
         */
        formatSimilarity: function(score) {
            const percentage = (score * 100).toFixed(1) + '%';
            let className = 'low';

            if (score > 0.85) {
                className = 'high';
            } else if (score > 0.60) {
                className = 'medium';
            }

            return '<span class="vnm-similarity-score ' + className + '">' + percentage + '</span>';
        },

        /**
         * Format strategy badge
         */
        formatStrategy: function(strategy) {
            const labels = {
                'reuse_existing': 'Reuse',
                'localize_content': 'Localize',
                'generate_new': 'Generate'
            };

            const className = strategy.replace('_', '-');
            const label = labels[strategy] || strategy;

            return '<span class="vnm-strategy-badge ' + className + '">' + label + '</span>';
        }
    };

    // Initialize when document is ready
    $(document).ready(function() {
        if ($('.vnm-optimizer-admin').length) {
            VNMOptimizer.init();
        }
    });

    // Expose to global scope
    window.VNMOptimizer = VNMOptimizer;

})(jQuery);
