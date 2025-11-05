"""
Data utilities for loading, saving, and downloading images.
"""
import requests
import cv2
import numpy as np

def download_image(url, destination_path):
    """
    Downloads an image from a URL and saves it to a destination path.

    Args:
        url (str): The URL of the image to download.
        destination_path (str): The path to save the downloaded image.
    """
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        with open(destination_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
    except requests.exceptions.RequestException as e:
        print(f"Error downloading image: {e}")
        raise

def load_image(path):
    """
    Loads an image from a path, converts it to float32, and normalizes to [0, 1].

    Args:
        path (str): The path to the image file.

    Returns:
        np.ndarray: The loaded and normalized image.
    """
    image = cv2.imread(path, cv2.IMREAD_COLOR)
    if image is None:
        raise FileNotFoundError(f"Image not found at path: {path}")
    return image.astype(np.float32) / 255.0

def save_image(path, image_array):
    """
    Saves an image array to a path, converting it back to uint8 [0, 255].

    Args:
        path (str): The path to save the image.
        image_array (np.ndarray): The image array to save.
    """
    image_to_save = (image_array * 255.0).clip(0, 255).astype(np.uint8)
    cv2.imwrite(path, image_to_save)
