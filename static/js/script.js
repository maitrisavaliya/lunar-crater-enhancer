// Theme toggle
function toggleTheme() {
    const body = document.body;
    const currentTheme = body.getAttribute('data-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    body.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
    
    document.getElementById('theme-icon').textContent = newTheme === 'dark' ? '☀️' : '🌙';
    document.getElementById('theme-text').textContent = newTheme === 'dark' ? 'Light Mode' : 'Dark Mode';
}

// Load saved theme
const savedTheme = localStorage.getItem('theme');
if (savedTheme) {
    document.body.setAttribute('data-theme', savedTheme);
    document.getElementById('theme-icon').textContent = savedTheme === 'dark' ? '☀️' : '🌙';
    document.getElementById('theme-text').textContent = savedTheme === 'dark' ? 'Light Mode' : 'Dark Mode';
}

// Accordion toggle
function toggleAccordion(header) {
    const accordion = header.parentElement;
    accordion.classList.toggle('active');
}

// Parameters configuration with detailed descriptions
const parameters = {
    novel: [
        {
            id: 'retinex',
            name: 'Multi-Scale Retinex',
            description: 'Advanced illumination normalization that mimics human visual perception. Excellent for images with uneven lighting and deep shadows.',
            enabled: true,
            controls: [
                { 
                    name: 'Sigma List', 
                    id: 'retinex_sigma_list', 
                    value: '15,80,250', 
                    type: 'text', 
                    tooltip: 'Scales for Gaussian blur (small values capture details, large values capture illumination)',
                    description: 'Three scales: 15(details), 80(mid-tones), 250(illumination)'
                },
                { 
                    name: 'Gain', 
                    id: 'retinex_gain', 
                    value: 1.2, 
                    min: 0.1, 
                    max: 3.0, 
                    step: 0.1, 
                    tooltip: 'Overall enhancement strength multiplier',
                    description: 'Higher values increase overall contrast (1.0-2.0 recommended)'
                },
                { 
                    name: 'Offset', 
                    id: 'retinex_offset', 
                    value: -30, 
                    min: -100, 
                    max: 100, 
                    step: 1, 
                    tooltip: 'Brightness adjustment offset',
                    description: 'Negative values darken, positive values brighten (-50 to 0 recommended)'
                }
            ]
        },
        {
            id: 'adaptive_gamma',
            name: 'Adaptive Gamma Correction',
            description: 'Spatially-varying gamma correction that adapts to local illumination. Perfect for non-uniform lighting conditions.',
            enabled: false,
            controls: [
                { 
                    name: 'Base Gamma', 
                    id: 'adaptive_gamma_base', 
                    value: 0.8, 
                    min: 0.1, 
                    max: 2.0, 
                    step: 0.1, 
                    tooltip: 'Starting gamma value applied to the image',
                    description: '0.5=brighter, 1.0=no change, 2.0=darker (0.7-1.2 recommended)'
                },
                { 
                    name: 'Sensitivity', 
                    id: 'adaptive_gamma_sensitivity', 
                    value: 0.3, 
                    min: 0.1, 
                    max: 1.0, 
                    step: 0.1, 
                    tooltip: 'How much the gamma adapts to local brightness',
                    description: 'Higher values make more aggressive local adjustments (0.2-0.5 recommended)'
                }
            ]
        },
        {
            id: 'guided_filter',
            name: 'Guided Image Filter',
            description: 'Superior edge-preserving smoothing with linear complexity. Maintains sharp edges while reducing noise.',
            enabled: false,
            controls: [
                { 
                    name: 'Radius', 
                    id: 'guided_filter_radius', 
                    value: 8, 
                    min: 1, 
                    max: 20, 
                    step: 1, 
                    tooltip: 'Size of the filter window',
                    description: 'Larger values create more smoothing (4-12 recommended)'
                },
                { 
                    name: 'Epsilon', 
                    id: 'guided_filter_eps', 
                    value: 0.2, 
                    min: 0.01, 
                    max: 1.0, 
                    step: 0.01, 
                    tooltip: 'Edge preservation parameter',
                    description: 'Smaller values preserve edges more strongly (0.1-0.4 recommended)'
                }
            ]
        },
        {
            id: 'laplacian',
            name: 'Laplacian Pyramid Enhancement',
            description: 'Multi-resolution enhancement using pyramid decomposition. Great for revealing fine details at multiple scales.',
            enabled: false,
            controls: [
                { 
                    name: 'Levels', 
                    id: 'laplacian_levels', 
                    value: 4, 
                    min: 2, 
                    max: 8, 
                    step: 1, 
                    tooltip: 'Number of pyramid decomposition levels',
                    description: 'More levels capture finer details (3-6 recommended)'
                },
                { 
                    name: 'Alpha', 
                    id: 'laplacian_alpha', 
                    value: 1.5, 
                    min: 0.5, 
                    max: 3.0, 
                    step: 0.1, 
                    tooltip: 'Detail enhancement factor',
                    description: 'Higher values enhance details more (1.2-2.0 recommended)'
                }
            ]
        },
        {
            id: 'frequency',
            name: 'Frequency Domain Enhancement',
            description: 'FFT-based selective frequency boosting. Enhances specific frequency ranges for optimal detail visibility.',
            enabled: false,
            controls: [
                { 
                    name: 'Low Freq Boost', 
                    id: 'freq_low_boost', 
                    value: 1.2, 
                    min: 0.5, 
                    max: 3.0, 
                    step: 0.1, 
                    tooltip: 'Boost factor for low frequencies',
                    description: 'Enhances overall brightness and contrast (1.0-1.5 recommended)'
                },
                { 
                    name: 'High Freq Boost', 
                    id: 'freq_high_boost', 
                    value: 2.0, 
                    min: 0.5, 
                    max: 5.0, 
                    step: 0.1, 
                    tooltip: 'Boost factor for high frequencies',
                    description: 'Enhances fine details and edges (1.5-3.0 recommended)'
                }
            ]
        }
    ],
    traditional: [
        {
            id: 'bilateral',
            name: 'Bilateral Filter',
            description: 'Traditional edge-preserving denoising filter. Reduces noise while maintaining edges.',
            enabled: true,
            controls: [
                { 
                    name: 'Diameter', 
                    id: 'bf_d', 
                    value: 9, 
                    min: 1, 
                    max: 25, 
                    step: 2, 
                    tooltip: 'Pixel neighborhood size for filtering',
                    description: 'Larger values smooth more (must be odd number, 5-15 recommended)'
                },
                { 
                    name: 'Sigma Color', 
                    id: 'bf_sigma_color', 
                    value: 75, 
                    min: 10, 
                    max: 200, 
                    step: 5, 
                    tooltip: 'Filter strength in color space',
                    description: 'Higher values preserve more color variation (50-100 recommended)'
                },
                { 
                    name: 'Sigma Space', 
                    id: 'bf_sigma_space', 
                    value: 75, 
                    min: 10, 
                    max: 200, 
                    step: 5, 
                    tooltip: 'Filter strength in coordinate space',
                    description: 'Higher values consider more distant pixels (50-100 recommended)'
                }
            ]
        },
        {
            id: 'clahe',
            name: 'CLAHE (Contrast Enhancement)',
            description: 'Contrast Limited Adaptive Histogram Equalization. Enhances local contrast without over-amplifying noise.',
            enabled: true,
            controls: [
                { 
                    name: 'Clip Limit', 
                    id: 'clahe_clip_limit', 
                    value: 2.0, 
                    min: 1.0, 
                    max: 10.0, 
                    step: 0.1, 
                    tooltip: 'Threshold for contrast limiting',
                    description: 'Higher values increase contrast but may amplify noise (1.5-3.0 recommended)'
                },
                { 
                    name: 'Tile Width', 
                    id: 'clahe_tile_grid_width', 
                    value: 8, 
                    min: 2, 
                    max: 32, 
                    step: 1, 
                    tooltip: 'Width of grid tiles for local processing',
                    description: 'Smaller tiles capture more local contrast (4-12 recommended)'
                },
                { 
                    name: 'Tile Height', 
                    id: 'clahe_tile_grid_height', 
                    value: 8, 
                    min: 2, 
                    max: 32, 
                    step: 1, 
                    tooltip: 'Height of grid tiles for local processing',
                    description: 'Smaller tiles capture more local contrast (4-12 recommended)'
                }
            ]
        },
        {
            id: 'unsharp',
            name: 'Unsharp Masking',
            description: 'Traditional sharpening technique. Enhances edges and fine details through contrast boost.',
            enabled: false,
            controls: [
                { 
                    name: 'Radius', 
                    id: 'usm_radius', 
                    value: 5, 
                    min: 1, 
                    max: 25, 
                    step: 2, 
                    tooltip: 'Blur radius for creating the mask',
                    description: 'Larger values affect larger features (must be odd, 3-9 recommended)'
                },
                { 
                    name: 'Amount', 
                    id: 'usm_amount', 
                    value: 1.0, 
                    min: 0.1, 
                    max: 5.0, 
                    step: 0.1, 
                    tooltip: 'Strength of sharpening effect',
                    description: 'Higher values create stronger sharpening (0.5-2.0 recommended)'
                }
            ]
        }
    ]
};

// Render parameters with descriptions
function renderParameters() {
    const novelContainer = document.getElementById('novelMethods');
    const traditionalContainer = document.getElementById('traditionalMethods');

    parameters.novel.forEach(param => {
        novelContainer.appendChild(createParamItem(param));
    });

    parameters.traditional.forEach(param => {
        traditionalContainer.appendChild(createParamItem(param));
    });
}

function createParamItem(param) {
    const div = document.createElement('div');
    div.className = 'param-item';
    
    let controlsHTML = '';
    param.controls.forEach(control => {
        controlsHTML += `
            <div class="param-control-row">
                <div class="param-control-header">
                    <span class="param-name">${control.name}</span>
                </div>
                <input type="${control.type || 'number'}" 
                       id="${control.id}" 
                       value="${control.value}"
                       ${control.min !== undefined ? `min="${control.min}"` : ''}
                       ${control.max !== undefined ? `max="${control.max}"` : ''}
                       ${control.step !== undefined ? `step="${control.step}"` : ''}
                       onchange="updatePreview()">
                <div class="parameter-description">${control.description}</div>
            </div>
        `;
    });

    div.innerHTML = `
        <div class="param-label">
            <div class="param-info-container">
                <input type="checkbox" id="${param.id}_enable" ${param.enabled ? 'checked' : ''} onchange="updatePreview()">
                <span>${param.name}</span>
            </div>
        </div>
        <div class="param-controls">
            ${controlsHTML}
        </div>
    `;

    return div;
}

// Image handling
let currentImage = null;
let currentImageFile = null;
let processedImage = null;

// Results and selection state
let currentResults = null;
let currentResultIndex = 0;

function renderResults(results) {
    const section = document.getElementById('resultsSection');
    const tabs = document.getElementById('resultTabs');
    const metrics = document.getElementById('resultMetrics');
    const tableContainer = document.getElementById('paramTableContainer');

    section.style.display = 'block';
    tabs.innerHTML = '';
    metrics.innerHTML = '';
    tableContainer.innerHTML = '';
    
    tabs.style.display = 'flex';
    tabs.style.flexWrap = 'wrap';
    tabs.style.gap = '8px';
    tabs.style.marginBottom = '15px';
    tabs.style.justifyContent = 'center';

    results.forEach((r, idx) => {
        const btn = document.createElement('button');
        btn.className = 'method-tab';
        if (idx === 0) btn.classList.add('active');
        btn.textContent = r.method;
        btn.onclick = () => selectResult(idx);
        tabs.appendChild(btn);
    });

    // Create comprehensive metrics table
    const table = document.createElement('table');
    table.style.width = '100%';
    table.style.borderCollapse = 'collapse';
    table.style.fontSize = '0.9em';
    
    // Create header row with method names
    const thead = document.createElement('thead');
    const headerRow = document.createElement('tr');
    
    // First column header for metrics
    const metricHeader = document.createElement('th');
    metricHeader.textContent = 'Metric';
    metricHeader.style.textAlign = 'left';
    metricHeader.style.padding = '10px';
    metricHeader.style.borderBottom = '2px solid var(--primary)';
    metricHeader.style.backgroundColor = 'var(--input-bg)';
    headerRow.appendChild(metricHeader);
    
    // Add method names as column headers
    results.forEach(r => {
        const th = document.createElement('th');
        th.textContent = r.method;
        th.style.textAlign = 'center';
        th.style.padding = '10px';
        th.style.borderBottom = '2px solid var(--primary)';
        th.style.backgroundColor = 'var(--input-bg)';
        th.style.fontWeight = '600';
        headerRow.appendChild(th);
    });
    thead.appendChild(headerRow);
    table.appendChild(thead);

    // Create rows for each metric
    const tbody = document.createElement('tbody');
    
    const metricDefinitions = [
        { key: 'psnr', label: 'PSNR (dB)', format: (v) => v?.toFixed(2) || 'N/A', desc: 'Peak Signal-to-Noise Ratio (higher is better)' },
        { key: 'ssim', label: 'SSIM', format: (v) => v?.toFixed(3) || 'N/A', desc: 'Structural Similarity Index (0-1, higher is better)' },
        { key: 'entropy', label: 'Entropy', format: (v) => v?.toFixed(3) || 'N/A', desc: 'Information content (higher = more details)' },
        { key: 'contrast', label: 'Contrast', format: (v) => v?.toFixed(1) || 'N/A', desc: 'Standard deviation (higher = more contrast)' },
        { key: 'snr', label: 'SNR (dB)', format: (v) => v?.toFixed(2) || 'N/A', desc: 'Signal-to-Noise Ratio (higher is better)' },
        { key: 'edge_preservation', label: 'Edge Preservation', format: (v) => v?.toFixed(3) || 'N/A', desc: 'Edge correlation (0-1, higher is better)' },
        { key: 'brightness_improvement', label: 'Brightness Δ', format: (v) => v?.toFixed(1) || 'N/A', desc: 'Brightness change from original' },
        { key: 'shadow_improvement', label: 'Shadow Improvement', format: (v) => v?.toFixed(1) || 'N/A', desc: 'Improvement in dark regions' }
    ];

    metricDefinitions.forEach(metric => {
        const tr = document.createElement('tr');
        
        // Add metric name in first column with tooltip
        const tdMetric = document.createElement('td');
        tdMetric.innerHTML = `
            <div style="display: flex; align-items: center; gap: 5px;">
                <span>${metric.label}</span>
            </div>
        `;
        tdMetric.style.padding = '8px';
        tdMetric.style.borderBottom = '1px solid var(--input-border)';
        tdMetric.style.fontWeight = '600';
        tdMetric.style.backgroundColor = 'var(--card-bg)';
        tr.appendChild(tdMetric);
        
        // Add values for each method
        results.forEach(r => {
            const tdValue = document.createElement('td');
            tdValue.style.padding = '8px';
            tdValue.style.borderBottom = '1px solid var(--input-border)';
            tdValue.style.textAlign = 'center';
            tdValue.style.backgroundColor = 'var(--card-bg)';
            
            const currentMetrics = r.metrics || {};
            const value = currentMetrics[metric.key];
            tdValue.textContent = metric.format(value);
            
            // Add color coding for better visualization
            if (metric.key === 'psnr' && value > 0) {
                tdValue.style.color = value > 30 ? '#10b981' : value > 20 ? '#f59e0b' : '#ef4444';
            } else if (metric.key === 'ssim' && value > 0) {
                tdValue.style.color = value > 0.8 ? '#10b981' : value > 0.6 ? '#f59e0b' : '#ef4444';
            }
            
            tr.appendChild(tdValue);
        });
        
        tbody.appendChild(tr);
    });
    
    table.appendChild(tbody);
    tableContainer.appendChild(table);

    // Show first result
    selectResult(0);
}

function selectResult(index) {
    if (!currentResults || index < 0 || index >= currentResults.length) return;
    
    // Update tab styles
    document.querySelectorAll('.method-tab').forEach((tab, idx) => {
        tab.classList.toggle('active', idx === index);
    });
    
    currentResultIndex = index;
    const r = currentResults[index];
    const imgData = 'data:image/jpeg;base64,' + r.image;
    document.getElementById('enhancedPreview').src = imgData;
    processedImage = imgData;
    document.getElementById('downloadBtn').style.display = 'block';

    // Update metrics display
    const metricsDiv = document.getElementById('resultMetrics');
    const resultMetrics = r.metrics || {};
    
    metricsDiv.innerHTML = `
        <div style="background: var(--input-bg); padding: 12px; border-radius: 8px; border-left: 4px solid var(--primary);">
            <h4 style="margin: 0 0 8px 0; color: var(--primary);">${r.method} - Key Metrics</h4>
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 8px; font-size: 0.9em;">
                <div><strong>PSNR:</strong> ${resultMetrics.psnr?.toFixed(2) || 'N/A'} dB</div>
                <div><strong>SSIM:</strong> ${resultMetrics.ssim?.toFixed(3) || 'N/A'}</div>
                <div><strong>Contrast:</strong> ${resultMetrics.contrast?.toFixed(1) || 'N/A'}</div>
                <div><strong>Edge Preservation:</strong> ${resultMetrics.edge_preservation?.toFixed(3) || 'N/A'}</div>
            </div>
        </div>
    `;
}

function handleImageUpload(event) {
    const file = event.target.files[0];
    if (file) {
        currentImageFile = file;
        document.getElementById('fileInfo').textContent = `Selected: ${file.name} (${(file.size / 1024 / 1024).toFixed(2)} MB)`;
        
        const reader = new FileReader();
        reader.onload = function(e) {
            currentImage = e.target.result;
            document.getElementById('originalPreview').src = currentImage;
            document.getElementById('previewContainer').classList.add('active');
            document.getElementById('processBtn').disabled = false;
            
            // Reset results when new image is uploaded
            document.getElementById('resultsSection').style.display = 'none';
            currentResults = null;
        };
        reader.readAsDataURL(file);
    }
}

function processImage() {
    if (!currentImageFile) return;

    document.getElementById('loading').classList.add('active');
    document.getElementById('processBtn').disabled = true;

    // Collect all parameters
    const formData = new FormData();
    formData.append('image', currentImageFile);

    // Add all parameter values
    [...parameters.novel, ...parameters.traditional].forEach(param => {
        const enableCheckbox = document.getElementById(`${param.id}_enable`);
        formData.append(`${param.id}_enable`, enableCheckbox ? enableCheckbox.checked : false);
        
        param.controls.forEach(control => {
            const input = document.getElementById(control.id);
            if (input) {
                formData.append(control.id, input.value);
            }
        });
    });

    // Send to backend
    fetch('/api/process', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.success && data.results) {
            // store results globally
            currentResults = data.results;
            currentResultIndex = 0;

            // Show the first result in the preview
            const firstImg = 'data:image/jpeg;base64,' + currentResults[0].image;
            document.getElementById('enhancedPreview').src = firstImg;
            document.getElementById('downloadBtn').style.display = 'block';
            processedImage = firstImg;

            // Render tabs, metrics and parameter table
            renderResults(currentResults);

            showNotification(`Processed ${currentResults.length} enhancement methods successfully!`, 'success');
        } else {
            showNotification('Error: ' + (data.error || 'Processing failed'), 'error');
        }
    })
    .catch(error => {
        showNotification('Processing failed: ' + error, 'error');
    })
    .finally(() => {
        document.getElementById('loading').classList.remove('active');
        document.getElementById('processBtn').disabled = false;
    });
}

function updatePreview() {
    // When parameters change, if image is already processed, reprocess automatically
    if (currentImage) {
        processImage();
    }
}

function downloadImage() {
    if (!processedImage) return;
    
    const link = document.createElement('a');
    link.href = processedImage;
    const methodName = currentResults ? currentResults[currentResultIndex].method : 'enhanced';
    link.download = `lunar_psr_${methodName.replace(/\s+/g, '_').toLowerCase()}.jpg`;
    link.click();
}

// Notification system
function showNotification(message, type) {
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 15px 20px;
        border-radius: 8px;
        color: white;
        font-weight: 600;
        z-index: 10000;
        animation: slideIn 0.3s ease;
        ${type === 'success' ? 'background: linear-gradient(90deg, #10b981, #059669);' : 'background: linear-gradient(90deg, #ef4444, #dc2626);'}
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.remove();
    }, 4000);
}

// Update accordion initialization to start contracted
document.addEventListener('DOMContentLoaded', function() {
    renderParameters();
    
    // Close all accordions by default
    const accordions = document.querySelectorAll('.accordion');
    accordions.forEach(accordion => {
        accordion.classList.remove('active');
    });
    
    // Initialize JS-driven tooltips to avoid clipping/styling issues
    initTooltips();
});

// JS-driven floating tooltip implementation
let _currentTooltip = null;

function initTooltips() {
    document.addEventListener('mouseover', handleTooltipMouseOver);
    document.addEventListener('mouseout', handleTooltipMouseOut);
    document.addEventListener('focusin', handleTooltipFocusIn);
    document.addEventListener('focusout', handleTooltipFocusOut);
    document.addEventListener('touchstart', handleTooltipTouch, {passive: true});
}

function handleTooltipMouseOver(e) {
    const t = e.target.closest('.tooltip');
    if (t) {
        showFloatingTooltip(t);
    }
}

function handleTooltipMouseOut(e) {
    const t = e.target.closest('.tooltip');
    if (t) {
        hideFloatingTooltip();
    }
}

function handleTooltipFocusIn(e) {
    const t = e.target.closest('.tooltip');
    if (t) showFloatingTooltip(t);
}

function handleTooltipFocusOut(e) {
    const t = e.target.closest('.tooltip');
    if (t) hideFloatingTooltip();
}

function handleTooltipTouch(e) {
    const t = e.target.closest('.tooltip');
    if (t) {
        if (_currentTooltip) {
            hideFloatingTooltip();
        } else {
            showFloatingTooltip(t);
            setTimeout(hideFloatingTooltip, 3000);
        }
    }
}

function showFloatingTooltip(el) {
    const text = el.getAttribute('data-tooltip');
    if (!text) return;
    hideFloatingTooltip();

    const tip = document.createElement('div');
    tip.className = 'floating-tooltip';
    tip.setAttribute('role', 'tooltip');
    tip.textContent = text;
    document.body.appendChild(tip);
    _currentTooltip = tip;

    const rect = el.getBoundingClientRect();
    const tipRect = tip.getBoundingClientRect();
    let left = rect.left + rect.width / 2 - tipRect.width / 2;
    let top = rect.top - tipRect.height - 12;

    const margin = 8;
    if (left < margin) left = margin;
    if (left + tipRect.width + margin > window.innerWidth) left = window.innerWidth - tipRect.width - margin;

    if (top < margin) {
        top = rect.bottom + 12;
    }

    tip.style.left = `${Math.round(left)}px`;
    tip.style.top = `${Math.round(top)}px`;
}

function hideFloatingTooltip() {
    if (_currentTooltip) {
        _currentTooltip.remove();
        _currentTooltip = null;
    }
}