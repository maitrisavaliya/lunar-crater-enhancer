import os
import cv2
import numpy as np
from flask import Flask, render_template, request, jsonify
import base64
from enhancement_method import AdvancedPSREnhancer
import logging

app = Flask(__name__)
app.config['SECRET_KEY'] = os.urandom(24)
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024

os.makedirs('static', exist_ok=True)
os.makedirs('templates', exist_ok=True)

DEFAULT_PARAMS = {
    "bf_d": 9, "bf_sigma_color": 75, "bf_sigma_space": 75,
    "clahe_clip_limit": 2.0, "clahe_tile_grid_width": 8, "clahe_tile_grid_height": 8,
    "usm_enable": False, "usm_radius": 5, "usm_amount": 1.0,
    "retinex_enable": True, "retinex_sigma_list": "[15, 80, 250]", "retinex_gain": 1.2, "retinex_offset": -30,
    "adaptive_gamma_enable": False, "adaptive_gamma_base": 0.8, "adaptive_gamma_sensitivity": 0.3,
    "guided_filter_enable": False, "guided_filter_radius": 8, "guided_filter_eps": 0.2,
    "laplacian_pyramid_enable": False, "laplacian_levels": 4, "laplacian_alpha": 1.5,
    "freq_domain_enable": False, "freq_low_boost": 1.2, "freq_high_boost": 2.0
}

def compute_comprehensive_metrics(original, processed):
    """Compute comprehensive image quality metrics"""
    metrics = {}
    
    try:
        # PSNR
        metrics['psnr'] = float(cv2.PSNR(original, processed))
    except Exception:
        metrics['psnr'] = 0.0

    try:
        # SSIM
        from skimage import metrics as sk_metrics
        metrics['ssim'] = float(sk_metrics.structural_similarity(original, processed))
    except Exception:
        metrics['ssim'] = 0.0

    try:
        # Entropy
        histogram = cv2.calcHist([processed], [0], None, [256], [0, 256])
        histogram = histogram / histogram.sum()
        entropy = -np.sum(histogram * np.log2(histogram + 1e-8))
        metrics['entropy'] = float(entropy[0])
    except Exception:
        metrics['entropy'] = 0.0

    try:
        # Contrast (standard deviation)
        metrics['contrast'] = float(np.std(processed))
    except Exception:
        metrics['contrast'] = 0.0

    try:
        # SNR
        signal_power = np.mean(processed) ** 2
        noise_power = np.var(processed)
        metrics['snr'] = float(10 * np.log10(signal_power / (noise_power + 1e-8)))
    except Exception:
        metrics['snr'] = 0.0

    try:
        # Edge preservation
        sobel_original = cv2.Sobel(original, cv2.CV_64F, 1, 1, ksize=3)
        sobel_processed = cv2.Sobel(processed, cv2.CV_64F, 1, 1, ksize=3)
        edge_correlation = np.corrcoef(sobel_original.flatten(), sobel_processed.flatten())[0, 1]
        metrics['edge_preservation'] = float(max(0, edge_correlation))
    except Exception:
        metrics['edge_preservation'] = 0.0

    try:
        # Brightness improvement
        metrics['brightness_improvement'] = float(np.mean(processed) - np.mean(original))
    except Exception:
        metrics['brightness_improvement'] = 0.0

    try:
        # Shadow detail enhancement (pixels < 50)
        shadow_mask = original < 50
        if np.sum(shadow_mask) > 0:
            shadow_improvement = np.mean(processed[shadow_mask] - original[shadow_mask])
            metrics['shadow_improvement'] = float(shadow_improvement)
        else:
            metrics['shadow_improvement'] = 0.0
    except Exception:
        metrics['shadow_improvement'] = 0.0

    return metrics

@app.route('/')
def index():
    return render_template('index.html', params=DEFAULT_PARAMS)

@app.route('/api/process', methods=['POST'])
def api_process():
    """API endpoint for AJAX image processing"""
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image provided'}), 400
        
        image_file = request.files['image']
        image_bytes = image_file.read()
        
        # Get parameters from form data
        params = {}
        for key in request.form:
            value = request.form[key]
            if value.lower() == 'true':
                params[key] = True
            elif value.lower() == 'false':
                params[key] = False
            else:
                try:
                    if '.' in value:
                        params[key] = float(value)
                    elif value.startswith('['):
                        params[key] = value
                    else:
                        params[key] = int(value)
                except:
                    params[key] = value
        
        # Process image and produce per-method results + metrics
        enhancer = AdvancedPSREnhancer()

        # decode image to numpy array
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError('Could not decode image.')

        if len(img.shape) == 3:
            original_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        else:
            original_gray = img.copy()

        results = []
        
        # Always include base traditional methods result
        base_enhanced = original_gray.copy()
        
        # Apply bilateral filter if enabled
        if params.get("bf_d", 9) > 0:
            bf_d_val = params.get("bf_d", 9)
            if bf_d_val % 2 == 0: 
                bf_d_val += 1
            base_enhanced = cv2.bilateralFilter(
                base_enhanced, 
                d=bf_d_val,
                sigmaColor=params.get("bf_sigma_color", 75), 
                sigmaSpace=params.get("bf_sigma_space", 75)
            )

        # Apply CLAHE if enabled
        if params.get("clahe_clip_limit", 2.0) > 0:
            clahe = cv2.createCLAHE(
                clipLimit=params.get("clahe_clip_limit", 2.0), 
                tileGridSize=(
                    params.get("clahe_tile_grid_width", 8), 
                    params.get("clahe_tile_grid_height", 8)
                )
            )
            base_enhanced = clahe.apply(base_enhanced)

        # Add base result
        _, buffer = cv2.imencode('.jpg', base_enhanced)
        base_metrics = compute_comprehensive_metrics(original_gray, base_enhanced)
        results.append({
            'method': 'Traditional (Base)',
            'image': base64.b64encode(buffer.tobytes()).decode('utf-8'),
            'metrics': base_metrics,
            'params': {'method': 'Bilateral + CLAHE'}
        })

        # Apply unsharp masking if enabled
        if params.get("usm_enable", False):
            usm_enhanced = base_enhanced.copy()
            usm_radius = params.get("usm_radius", 5)
            if usm_radius % 2 == 0: 
                usm_radius += 1
            blurred = cv2.GaussianBlur(usm_enhanced, (usm_radius, usm_radius), 0)
            usm_enhanced = cv2.addWeighted(
                usm_enhanced, 
                1.0 + params.get("usm_amount", 1.0), 
                blurred, 
                -params.get("usm_amount", 1.0), 
                0
            )
            _, buffer = cv2.imencode('.jpg', usm_enhanced)
            usm_metrics = compute_comprehensive_metrics(original_gray, usm_enhanced)
            results.append({
                'method': 'Traditional + Unsharp',
                'image': base64.b64encode(buffer.tobytes()).decode('utf-8'),
                'metrics': usm_metrics,
                'params': {'method': 'Bilateral + CLAHE + Unsharp Masking'}
            })

        # Process novel methods
        novel_methods = [
            ('Multi-Scale Retinex', 'retinex_enable', 'retinex'),
            ('Adaptive Gamma', 'adaptive_gamma_enable', 'adaptive_gamma'),
            ('Guided Filter', 'guided_filter_enable', 'guided_filter'),
            ('Laplacian Pyramid', 'laplacian_pyramid_enable', 'laplacian'),
            ('Frequency Domain', 'freq_domain_enable', 'frequency')
        ]

        for method_name, flag, method_key in novel_methods:
            if params.get(flag, False):
                try:
                    proc_img = base_enhanced.copy()
                    
                    if method_key == 'retinex':
                        sigma_list = enhancer._parse_list(params.get('retinex_sigma_list', '[15, 80, 250]'))
                        proc_img = enhancer.multi_scale_retinex(
                            proc_img, 
                            sigma_list,
                            params.get('retinex_gain', 1.2),
                            params.get('retinex_offset', -30)
                        )
                    elif method_key == 'adaptive_gamma':
                        proc_img = enhancer.adaptive_gamma_correction(
                            proc_img,
                            params.get('adaptive_gamma_base', 0.8),
                            params.get('adaptive_gamma_sensitivity', 0.3)
                        )
                    elif method_key == 'guided_filter':
                        proc_img = enhancer.guided_image_filter(
                            proc_img,
                            params.get('guided_filter_radius', 8),
                            params.get('guided_filter_eps', 0.2)
                        )
                    elif method_key == 'laplacian':
                        proc_img = enhancer.laplacian_pyramid_enhancement(
                            proc_img,
                            params.get('laplacian_levels', 4),
                            params.get('laplacian_alpha', 1.5)
                        )
                    elif method_key == 'frequency':
                        proc_img = enhancer.frequency_domain_enhancement(
                            proc_img,
                            params.get('freq_low_boost', 1.2),
                            params.get('freq_high_boost', 2.0)
                        )

                    _, buffer = cv2.imencode('.jpg', proc_img)
                    method_metrics = compute_comprehensive_metrics(original_gray, proc_img)
                    results.append({
                        'method': method_name,
                        'image': base64.b64encode(buffer.tobytes()).decode('utf-8'),
                        'metrics': method_metrics,
                        'params': {'method': method_name}
                    })

                except Exception as e:
                    logging.error(f"Error processing {method_name}: {str(e)}")
                    continue

        # If no methods selected, ensure at least base result is returned
        if len(results) == 0:
            _, buffer = cv2.imencode('.jpg', original_gray)
            base_metrics = compute_comprehensive_metrics(original_gray, original_gray)
            results.append({
                'method': 'Original',
                'image': base64.b64encode(buffer.tobytes()).decode('utf-8'),
                'metrics': base_metrics,
                'params': {'method': 'No processing'}
            })

        return jsonify({'success': True, 'results': results})
        
    except Exception as e:
        logging.error(f"Processing error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/method_info/<method_name>')
def method_info(method_name):
    method_details = {
        'retinex': {
            'name': 'Multi-Scale Retinex',
            'description': 'Advanced illumination normalization based on human visual perception',
            'paper': 'Jobson et al., "A multiscale retinex for bridging the gap between color images and the human observation of scenes"',
            'benefits': ['Excellent for uneven illumination', 'Preserves color relationships', 'Handles extreme lighting'],
            'parameters': {
                'sigma_list': 'Gaussian blur scales: small for details, large for illumination',
                'gain': 'Overall enhancement strength multiplier',
                'offset': 'Brightness adjustment offset'
            }
        },
        'adaptive_gamma': {
            'name': 'Adaptive Gamma Correction',
            'description': 'Spatially-varying gamma correction based on local statistics',
            'paper': 'Novel implementation for lunar PSR images',
            'benefits': ['Non-uniform illumination correction', 'Preserves local contrast', 'Computationally efficient'],
            'parameters': {
                'base_gamma': 'Starting gamma value (0.5=brighter, 2.0=darker)',
                'sensitivity': 'Adaptation to local brightness changes'
            }
        },
        'guided_filter': {
            'name': 'Guided Image Filter',
            'description': 'Edge-preserving smoothing superior to bilateral filtering',
            'paper': 'He et al., "Guided Image Filtering"',
            'benefits': ['Better edge preservation', 'Linear time complexity', 'Non-iterative'],
            'parameters': {
                'radius': 'Filter window size (larger=more smoothing)',
                'epsilon': 'Edge preservation strength (smaller=stronger edges)'
            }
        }
    }
    return jsonify(method_details.get(method_name, {}))

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    app.logger.setLevel(logging.INFO)
    # Use environment variables for configuration
    debug_mode = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=debug_mode, host='0.0.0.0', port=port)