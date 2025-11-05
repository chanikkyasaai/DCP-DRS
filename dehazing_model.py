"""
Implementation of the Dark Channel Prior (DCP) algorithm for image dehazing.
Includes Guided Filter for transmission map refinement to eliminate halo artifacts.
"""
import cv2
import numpy as np

def box_filter(image, radius):
    """
    Fast box filter implementation using cumulative sum.
    
    Args:
        image (np.ndarray): Input image
        radius (int): Filter radius
        
    Returns:
        np.ndarray: Box-filtered image
    """
    h, w = image.shape[:2]
    
    # Compute cumulative sum
    cumsum = np.cumsum(image, axis=0)
    
    # Top and bottom boundary handling
    result = np.zeros_like(image)
    result[:radius+1] = cumsum[radius:2*radius+1]
    result[radius+1:h-radius] = cumsum[2*radius+1:] - cumsum[:h-2*radius-1]
    result[h-radius:] = np.tile(cumsum[-1], (radius, 1)) - cumsum[h-2*radius-1:h-radius-1]
    
    # Compute cumulative sum along horizontal axis
    cumsum = np.cumsum(result, axis=1)
    
    # Left and right boundary handling
    result[:, :radius+1] = cumsum[:, radius:2*radius+1]
    result[:, radius+1:w-radius] = cumsum[:, 2*radius+1:] - cumsum[:, :w-2*radius-1]
    result[:, w-radius:] = np.tile(cumsum[:, -1:], (1, radius)) - cumsum[:, w-2*radius-1:w-radius-1]
    
    return result

def guided_filter_refinement(transmission_map, guide_image, radius, epsilon):
    """
    Applies Guided Filter to refine the transmission map, eliminating halo artifacts.
    
    The Guided Filter is an edge-preserving smoothing filter that uses a guidance image
    to determine the filter kernel. It smooths the transmission map while preserving edges
    present in the original hazy image.
    
    Args:
        transmission_map (np.ndarray): Raw transmission map (H x W)
        guide_image (np.ndarray): Guidance image (original hazy image, H x W x 3 or H x W)
        radius (int): Filter radius for local window size
        epsilon (float): Regularization parameter for edge preservation
        
    Returns:
        np.ndarray: Refined transmission map (H x W)
    """
    # Convert guide image to grayscale if it's a color image
    if len(guide_image.shape) == 3:
        guide = cv2.cvtColor((guide_image * 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    else:
        guide = guide_image.astype(np.float32)
    
    # Input transmission map
    p = transmission_map.astype(np.float32)
    
    # Get image dimensions
    h, w = guide.shape
    N = box_filter(np.ones((h, w), dtype=np.float32), radius)
    
    # Compute mean of guide image (I) and input transmission (p)
    mean_I = box_filter(guide, radius) / N
    mean_p = box_filter(p, radius) / N
    
    # Compute correlation between I and p
    mean_Ip = box_filter(guide * p, radius) / N
    
    # Compute variance of I
    mean_II = box_filter(guide * guide, radius) / N
    
    # Compute covariance
    cov_Ip = mean_Ip - mean_I * mean_p
    
    # Compute variance
    var_I = mean_II - mean_I * mean_I
    
    # Compute linear coefficients a and b
    a = cov_Ip / (var_I + epsilon)
    b = mean_p - a * mean_I
    
    # Compute mean of a and b
    mean_a = box_filter(a, radius) / N
    mean_b = box_filter(b, radius) / N
    
    # Compute refined transmission map
    refined_transmission = mean_a * guide + mean_b
    
    return refined_transmission

def get_dark_channel(image, window_size):
    """
    Calculates the dark channel of an image.

    Args:
        image (np.ndarray): The input image.
        window_size (int): The size of the window for the minimum filter.

    Returns:
        np.ndarray: The dark channel of the image.
    """
    min_channel = np.min(image, axis=2)
    kernel = np.ones((window_size, window_size), np.uint8)
    dark_channel = cv2.erode(min_channel, kernel)
    return dark_channel

def estimate_atmospheric_light(image, dark_channel):
    """
    Estimates the atmospheric light 'A' from the image.

    Args:
        image (np.ndarray): The input hazy image.
        dark_channel (np.ndarray): The dark channel of the hazy image.

    Returns:
        np.ndarray: The estimated atmospheric light (1D array with 3 values for BGR channels).
    """
    h, w, _ = image.shape
    num_pixels = h * w
    # Increased from 0.1% to 0.5% to capture the absolute brightest haze regions
    num_search_pixels = int(max(num_pixels * 0.005, 1))

    flat_dark_channel = dark_channel.flatten()
    flat_image = image.reshape(num_pixels, 3)

    search_indices = np.argsort(flat_dark_channel)[-num_search_pixels:]
    
    brightest_pixels = flat_image[search_indices]
    A = np.max(brightest_pixels, axis=0)
    
    # Ensure A is a 1D array with shape (3,) for proper broadcasting
    return A.astype(np.float32)

def estimate_transmission(image, A, window_size, omega):
    """
    Estimates the transmission map 't' from the image and atmospheric light.

    Args:
        image (np.ndarray): The input hazy image.
        A (np.ndarray): The estimated atmospheric light.
        window_size (int): The size of the window for the dark channel calculation.
        omega (float): The omega factor for transmission estimation.

    Returns:
        np.ndarray: The estimated transmission map.
    """
    normalized_image = image / A
    transmission_dark_channel = get_dark_channel(normalized_image, window_size)
    t = 1 - omega * transmission_dark_channel
    return t

def restore_image(image, t, A, epsilon):
    """
    Restores the dehazed image using the atmospheric scattering model.

    Args:
        image (np.ndarray): The input hazy image (H x W x 3).
        t (np.ndarray): The estimated transmission map (H x W).
        A (np.ndarray): The estimated atmospheric light (3,).
        epsilon (float): A small value to avoid division by zero (not used, but kept for API compatibility).

    Returns:
        np.ndarray: The restored (dehazed) image.
    """
    # CRITICAL FIX 1: Clamp transmission to prevent noise amplification and halos
    # Using 0.4 as minimum to prevent over-dehazing and color artifacts
    t_clamped = np.maximum(t, 0.4)
    
    # Reshape transmission map for broadcasting: (H, W) -> (H, W, 1)
    t_reshaped = t_clamped[:, :, np.newaxis]
    
    # Reshape A for explicit broadcasting: (3,) -> (1, 1, 3)
    A_reshaped = A.reshape(1, 1, 3)
    
    # CRITICAL FIX 2: Apply the atmospheric scattering restoration formula correctly
    # Formula: Restored = (Image - A) / t + A
    restored_image = ((image - A_reshaped) / t_reshaped) + A_reshaped
    
    # Clip to valid range [0, 1] to prevent overflow artifacts
    return np.clip(restored_image, 0, 1)
