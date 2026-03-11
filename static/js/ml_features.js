/**
 * ML Features JavaScript
 * Handles dynamic loading and interaction with ML features
 */

// Load recommendations dynamically
async function loadRecommendations(containerId = 'ml-recommendations', count = 5) {
    try {
        const response = await fetch(`/ml/recommendations?n=${count}`);
        const data = await response.json();
        
        if (data.success && data.recommendations) {
            displayRecommendations(data.recommendations, containerId);
        }
    } catch (error) {
        console.error('Error loading recommendations:', error);
    }
}

// Display recommendations in the UI
function displayRecommendations(items, containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;
    
    let html = '<div class="row g-3">';
    
    items.forEach(item => {
        html += `
            <div class="col-md-4 col-lg-3">
                <div class="card h-100 recommendation-card">
                    <div class="card-body">
                        <span class="badge bg-primary mb-2">${item.category}</span>
                        <h6 class="card-title">${item.name}</h6>
                        <p class="card-text small text-muted">${item.description || ''}</p>
                        <div class="d-flex justify-content-between align-items-center">
                            <span class="h5 mb-0 text-primary">₹${item.price}</span>
                            <button onclick="addToCart(${item.item_id})" class="btn btn-sm btn-primary">
                                <i class="bi bi-cart-plus"></i> Add
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `;
    });
    
    html += '</div>';
    container.innerHTML = html;
}

// Load demand forecast
async function loadDemandForecast(days = 7) {
    try {
        const response = await fetch(`/ml/demand/forecast?days=${days}`);
        const data = await response.json();
        
        if (data.success && data.forecast) {
            displayDemandForecast(data.forecast);
        }
    } catch (error) {
        console.error('Error loading demand forecast:', error);
    }
}

// Display demand forecast chart
function displayDemandForecast(forecast) {
    const canvas = document.getElementById('demandForecastChart');
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: forecast.map(d => d.date),
            datasets: [{
                label: 'Predicted Orders',
                data: forecast.map(d => d.predicted_orders),
                borderColor: 'rgb(13, 110, 253)',
                backgroundColor: 'rgba(13, 110, 253, 0.1)',
                tension: 0.4,
                fill: true
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: true
                }
            },
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
}

// Load popular items
async function loadPopularItems(containerId = 'popular-items', count = 10) {
    try {
        const response = await fetch(`/ml/orders/popular?n=${count}`);
        const data = await response.json();
        
        if (data.success && data.popular_items) {
            displayPopularItems(data.popular_items, containerId);
        }
    } catch (error) {
        console.error('Error loading popular items:', error);
    }
}

// Display popular items
function displayPopularItems(items, containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;
    
    let html = '<div class="row g-3">';
    
    items.forEach((item, index) => {
        html += `
            <div class="col-md-4 col-lg-2">
                <div class="text-center p-3 border rounded">
                    <i class="bi bi-trophy-fill text-warning" style="font-size: 2rem;"></i>
                    <h6 class="mt-2 mb-1">${item.name}</h6>
                    <small class="text-muted">₹${item.price}</small>
                </div>
            </div>
        `;
    });
    
    html += '</div>';
    container.innerHTML = html;
}

// Load user segment
async function loadUserSegment() {
    try {
        const response = await fetch('/ml/segments/my-segment');
        const data = await response.json();
        
        if (data.success && data.segment) {
            displayUserSegment(data.segment);
        }
    } catch (error) {
        console.error('Error loading user segment:', error);
    }
}

// Display user segment badge
function displayUserSegment(segment) {
    const container = document.getElementById('user-segment');
    if (!container) return;
    
    const badgeClass = {
        'Frequent': 'bg-success',
        'Premium': 'bg-warning',
        'Regular': 'bg-info',
        'Occasional': 'bg-secondary'
    }[segment] || 'bg-secondary';
    
    container.innerHTML = `<span class="badge ${badgeClass}">${segment} Customer</span>`;
}

// Load pricing insights
async function loadPricingInsights() {
    try {
        const response = await fetch('/ml/pricing/insights');
        const data = await response.json();
        
        if (data.success && data.insights) {
            displayPricingInsights(data.insights);
        }
    } catch (error) {
        console.error('Error loading pricing insights:', error);
    }
}

// Display pricing insights
function displayPricingInsights(insights) {
    // Update underpriced count
    const underpricedEl = document.getElementById('underpriced-count');
    if (underpricedEl) {
        underpricedEl.textContent = insights.underpriced.length;
    }
    
    // Update overpriced count
    const overpricedEl = document.getElementById('overpriced-count');
    if (overpricedEl) {
        overpricedEl.textContent = insights.overpriced.length;
    }
    
    // Update optimal count
    const optimalEl = document.getElementById('optimal-count');
    if (optimalEl) {
        optimalEl.textContent = insights.optimal.length;
    }
}

// Load anomalies
async function loadAnomalies(days = 7) {
    try {
        const response = await fetch(`/ml/anomalies/detect?days=${days}`);
        const data = await response.json();
        
        if (data.success && data.anomalies) {
            displayAnomalies(data.anomalies);
        }
    } catch (error) {
        console.error('Error loading anomalies:', error);
    }
}

// Display anomalies
function displayAnomalies(anomalies) {
    const container = document.getElementById('anomalies-list');
    if (!container) return;
    
    if (anomalies.length === 0) {
        container.innerHTML = '<p class="text-muted">No anomalies detected</p>';
        return;
    }
    
    let html = '<div class="list-group">';
    
    anomalies.slice(0, 5).forEach(anomaly => {
        html += `
            <div class="list-group-item">
                <div class="d-flex justify-content-between">
                    <strong>${anomaly.token_number}</strong>
                    <span class="badge bg-danger">Anomaly</span>
                </div>
                <small class="text-muted">${anomaly.reason}</small>
                <div class="mt-1">
                    <small>Amount: ₹${anomaly.total_amount} | ${anomaly.created_at}</small>
                </div>
            </div>
        `;
    });
    
    html += '</div>';
    container.innerHTML = html;
}

// Check ML system health
async function checkMLHealth() {
    try {
        const response = await fetch('/ml/health');
        const data = await response.json();
        
        if (data.success) {
            console.log('ML System Status:', data.status);
            return true;
        }
        return false;
    } catch (error) {
        console.error('ML system health check failed:', error);
        return false;
    }
}

// Train all models (admin only)
async function trainAllModels() {
    const button = document.getElementById('train-models-btn');
    if (button) {
        button.disabled = true;
        button.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Training...';
    }
    
    try {
        const response = await fetch('/ml/train/all', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        const data = await response.json();
        
        if (data.success) {
            alert('Models trained successfully!');
            location.reload();
        } else {
            alert('Training failed. Check console for details.');
        }
    } catch (error) {
        console.error('Error training models:', error);
        alert('Error training models');
    } finally {
        if (button) {
            button.disabled = false;
            button.innerHTML = '<i class="bi bi-gear me-2"></i>Train Models';
        }
    }
}

// Refresh ML data
function refreshMLData() {
    const userRole = document.body.dataset.userRole;
    
    if (userRole === 'user') {
        loadRecommendations();
        loadUserSegment();
    } else if (userRole === 'provider') {
        loadDemandForecast();
        loadPopularItems();
        loadPricingInsights();
        loadAnomalies();
    } else if (userRole === 'admin') {
        loadAnomalies(30);
    }
}

// Initialize ML features on page load
document.addEventListener('DOMContentLoaded', function() {
    // Check if ML system is available
    checkMLHealth();
    
    // Auto-refresh ML data every 5 minutes
    setInterval(refreshMLData, 5 * 60 * 1000);
});

// Export functions for use in other scripts
window.MLFeatures = {
    loadRecommendations,
    loadDemandForecast,
    loadPopularItems,
    loadUserSegment,
    loadPricingInsights,
    loadAnomalies,
    checkMLHealth,
    trainAllModels,
    refreshMLData
};
