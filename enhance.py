#!/usr/bin/env python3
import argparse
import os
import cv2
import numpy as np
from enhancement_method import AdvancedPSREnhancer

def process_image(input_path, output_path, method='retinex', **kwargs):
    """Process a single image with specified enhancement method"""
    # Initialize enhancer
    enhancer = AdvancedPSREnhancer()
    
    # Read image
    img = cv2.imread(input_path, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError(f"Could not read image: {input_path}")
    
    # Convert to grayscale if needed
    if len(img.shape) == 3:
        img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Apply enhancement based on method
    if method == 'retinex':
        sigma_list = [int(s) for s in kwargs.get('sigma', '15,80,250').split(',')]
        gain = float(kwargs.get('gain', 1.2))
        offset = float(kwargs.get('offset', -30))
        enhanced = enhancer.multi_scale_retinex(img, sigma_list, gain, offset)
    
    elif method == 'gamma':
        base = float(kwargs.get('base', 0.8))
        sensitivity = float(kwargs.get('sensitivity', 0.3))
        enhanced = enhancer.adaptive_gamma_correction(img, base, sensitivity)
    
    elif method == 'guided':
        radius = int(kwargs.get('radius', 8))
        eps = float(kwargs.get('eps', 0.2))
        enhanced = enhancer.guided_image_filter(img, radius, eps)
    
    elif method == 'laplacian':
        levels = int(kwargs.get('levels', 4))
        alpha = float(kwargs.get('alpha', 1.5))
        enhanced = enhancer.laplacian_pyramid_enhancement(img, levels, alpha)
    
    elif method == 'frequency':
        low_boost = float(kwargs.get('low_boost', 1.2))
        high_boost = float(kwargs.get('high_boost', 2.0))
        enhanced = enhancer.frequency_domain_enhancement(img, low_boost, high_boost)
    
    else:
        raise ValueError(f"Unknown method: {method}")
    
    # Save enhanced image
    cv2.imwrite(output_path, enhanced)
    print(f"Enhanced image saved to: {output_path}")

def process_directory(input_dir, output_dir, **kwargs):
    """Process all images in a directory"""
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    extensions = ['.jpg', '.jpeg', '.png', '.tif', '.tiff']
    
    for filename in os.listdir(input_dir):
        if any(filename.lower().endswith(ext) for ext in extensions):
            input_path = os.path.join(input_dir, filename)
            output_path = os.path.join(output_dir, f"enhanced_{filename}")
            try:
                process_image(input_path, output_path, **kwargs)
            except Exception as e:
                print(f"Error processing {filename}: {str(e)}")

def main():
    parser = argparse.ArgumentParser(description="Enhance lunar crater images using various methods")
    
    parser.add_argument('--input', required=True, help='Input image path or directory')
    parser.add_argument('--output', required=True, help='Output image path or directory')
    parser.add_argument('--method', default='retinex', 
                      choices=['retinex', 'gamma', 'guided', 'laplacian', 'frequency'],
                      help='Enhancement method to use')
    
    # Method-specific parameters
    parser.add_argument('--sigma', help='Sigma values for retinex (comma-separated)')
    parser.add_argument('--gain', type=float, help='Gain for retinex')
    parser.add_argument('--offset', type=float, help='Offset for retinex')
    parser.add_argument('--base', type=float, help='Base gamma value')
    parser.add_argument('--sensitivity', type=float, help='Gamma sensitivity')
    parser.add_argument('--radius', type=int, help='Radius for guided filter')
    parser.add_argument('--eps', type=float, help='Epsilon for guided filter')
    parser.add_argument('--levels', type=int, help='Levels for Laplacian pyramid')
    parser.add_argument('--alpha', type=float, help='Alpha for Laplacian pyramid')
    parser.add_argument('--low-boost', type=float, help='Low frequency boost')
    parser.add_argument('--high-boost', type=float, help='High frequency boost')
    
    args = parser.parse_args()
    
    # Convert args to dict and remove None values
    kwargs = {k: v for k, v in vars(args).items() if v is not None and k not in ['input', 'output']}
    
    if os.path.isdir(args.input):
        process_directory(args.input, args.output, **kwargs)
    else:
        process_image(args.input, args.output, **kwargs)

if __name__ == '__main__':
    main()