import cv2
import numpy as np
from scipy.fft import fft2, ifft2
import ast

class AdvancedPSREnhancer:
    def __init__(self):
        self.enhancement_methods = {}
        self.comparison_results = {}
    
    def multi_scale_retinex(self, image, sigma_list, gain=1.2, offset=-30):
        """
        Multi-Scale Retinex for illumination normalization
        
        Parameters:
        - sigma_list: List of Gaussian blur scales [small, medium, large]
          Small values (15-30) capture fine details
          Medium values (80-120) capture medium features  
          Large values (200-300) capture illumination
        - gain: Enhancement strength (0.5-2.0)
        - offset: Brightness adjustment (-50 to 50)
        """
        if len(image.shape) == 3:
            image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        image = image.astype(np.float64) + 1.0
        retinex_sum = np.zeros_like(image)
        for sigma in sigma_list:
            gaussian = cv2.GaussianBlur(image, (0, 0), sigma)
            gaussian = gaussian.astype(np.float64) + 1.0
            retinex_sum += np.log10(image) - np.log10(gaussian)
        
        retinex = retinex_sum / len(sigma_list)
        retinex = gain * retinex + offset
        retinex = np.clip(retinex, 0, 255)
        return retinex.astype(np.uint8)
    
    def adaptive_gamma_correction(self, image, base_gamma=0.8, sensitivity=0.3):
        """
        Adaptive Gamma Correction for non-uniform lighting
        
        Parameters:
        - base_gamma: Starting gamma value (0.3-2.0)
          0.5 = much brighter, 1.0 = no change, 2.0 = much darker
        - sensitivity: Local adaptation strength (0.1-1.0)
          Higher values make more aggressive local adjustments
        """
        if len(image.shape) == 3:
            image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        kernel = np.ones((21, 21)) / (21 * 21)
        local_mean = cv2.filter2D(image.astype(np.float32), -1, kernel)
        normalized_mean = local_mean / 255.0
        adaptive_gamma = base_gamma + sensitivity * (0.5 - normalized_mean)
        adaptive_gamma = np.clip(adaptive_gamma, 0.3, 2.0)
        
        normalized_img = image.astype(np.float32) / 255.0
        enhanced = np.power(normalized_img[:, :, np.newaxis], adaptive_gamma[:, :, np.newaxis])
        enhanced = (enhanced[:, :, 0] * 255).astype(np.uint8)
        return enhanced
    
    def guided_image_filter(self, image, radius=8, eps=0.2):
        """
        Guided Filter for edge-preserving smoothing
        
        Parameters:
        - radius: Filter window size (1-20 pixels)
          Larger values create more smoothing but may blur details
        - eps: Edge preservation parameter (0.01-1.0)
          Smaller values preserve edges more strongly
        """
        if len(image.shape) == 3:
            image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        I = image.astype(np.float64) / 255.0
        mean_I = cv2.boxFilter(I, cv2.CV_64F, (radius, radius))
        corr_I = cv2.boxFilter(I * I, cv2.CV_64F, (radius, radius))
        var_I = corr_I - mean_I * mean_I
        
        a = var_I / (var_I + eps)
        b = mean_I - a * mean_I
        
        mean_a = cv2.boxFilter(a, cv2.CV_64F, (radius, radius))
        mean_b = cv2.boxFilter(b, cv2.CV_64F, (radius, radius))
        
        enhanced = mean_a * I + mean_b
        enhanced = np.clip(enhanced * 255, 0, 255).astype(np.uint8)
        return enhanced
    
    def laplacian_pyramid_enhancement(self, image, levels=4, alpha=1.5):
        """
        Laplacian Pyramid for multi-scale enhancement
        
        Parameters:
        - levels: Number of pyramid decomposition levels (2-8)
          More levels capture finer details but increase processing time
        - alpha: Detail enhancement factor (0.5-3.0)
          Higher values enhance details more aggressively
        """
        if len(image.shape) == 3:
            image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        gaussian_pyramid = [image.astype(np.float64)]
        for i in range(levels):
            gaussian_pyramid.append(cv2.pyrDown(gaussian_pyramid[-1]))
        
        laplacian_pyramid = []
        for i in range(levels):
            expanded = cv2.pyrUp(gaussian_pyramid[i + 1])
            if expanded.shape != gaussian_pyramid[i].shape:
                expanded = cv2.resize(expanded, (gaussian_pyramid[i].shape[1], gaussian_pyramid[i].shape[0]))
            laplacian = gaussian_pyramid[i] - expanded
            laplacian_pyramid.append(laplacian)
        laplacian_pyramid.append(gaussian_pyramid[-1])
        
        enhanced_laplacian = []
        for i, lap in enumerate(laplacian_pyramid[:-1]):
            enhancement_factor = alpha * (1.0 - i * 0.2)
            enhanced_lap = lap * enhancement_factor
            enhanced_laplacian.append(enhanced_lap)
        enhanced_laplacian.append(laplacian_pyramid[-1])
        
        reconstructed = enhanced_laplacian[-1]
        for i in range(levels - 1, -1, -1):
            expanded = cv2.pyrUp(reconstructed)
            if expanded.shape != enhanced_laplacian[i].shape:
                expanded = cv2.resize(expanded, (enhanced_laplacian[i].shape[1], enhanced_laplacian[i].shape[0]))
            reconstructed = expanded + enhanced_laplacian[i]
        
        reconstructed = np.clip(reconstructed, 0, 255).astype(np.uint8)
        return reconstructed
    
    def frequency_domain_enhancement(self, image, low_freq_boost=1.2, high_freq_boost=2.0):
        """
        Frequency Domain Enhancement using FFT
        
        Parameters:
        - low_freq_boost: Low frequency enhancement (0.5-3.0)
          Enhances overall brightness and contrast
        - high_freq_boost: High frequency enhancement (0.5-5.0)  
          Enhances fine details and edges
        """
        if len(image.shape) == 3:
            image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        f_transform = fft2(image.astype(np.float64))
        f_shift = np.fft.fftshift(f_transform)
        
        rows, cols = image.shape
        crow, ccol = rows // 2, cols // 2
        y, x = np.ogrid[:rows, :cols]
        distance = np.sqrt((x - ccol) ** 2 + (y - crow) ** 2)
        
        low_freq_mask = distance < min(rows, cols) * 0.1
        high_freq_mask = distance > min(rows, cols) * 0.3
        
        enhanced_fft = f_shift.copy()
        enhanced_fft[low_freq_mask] *= low_freq_boost
        enhanced_fft[high_freq_mask] *= high_freq_boost
        
        f_ishift = np.fft.ifftshift(enhanced_fft)
        enhanced = ifft2(f_ishift)
        enhanced = np.abs(enhanced)
        enhanced = np.clip(enhanced, 0, 255).astype(np.uint8)
        return enhanced
    
    def _parse_list(self, list_str):
        try:
            if isinstance(list_str, list):
                return list_str
            return ast.literal_eval(list_str)
        except:
            return [15, 80, 250]