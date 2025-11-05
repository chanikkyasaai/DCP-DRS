"""
Main execution script for the DCP Image Dehazing Model.
"""
import os
import cv2
import matplotlib.pyplot as plt
from config import (
    H, W, OUTPUT_DIR, DATA_DIR, HAZY_IMAGE_URL, 
    WINDOW_SIZE, OMEGA, EPSILON, GUIDED_RADIUS, GUIDED_EPSILON
)
from data_utils import download_image, load_image, save_image
from dehazing_model import (
    get_dark_channel, estimate_atmospheric_light, 
    estimate_transmission, guided_filter_refinement, restore_image
)

def main():
    """
    Main function to run the image dehazing pipeline.
    """
    # --- 1. Setup Directories ---
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    hazy_image_path = os.path.join(DATA_DIR, '1.jpg')
    
    # # --- 2. Download Image ---
    # print("Downloading hazy image...")
    # download_image(HAZY_IMAGE_URL, hazy_image_path)
    # print("Download complete.")

    # --- 3. Load and Resize Image ---
    print("Loading and resizing image...")
    hazy_image = load_image(hazy_image_path)
    hazy_image_resized = cv2.resize(hazy_image, (W, H))
    print("Image loaded and resized.")

    # --- 4. Dehazing Algorithm ---
    print("Applying Dark Channel Prior (DCP) algorithm...")
    
    # Step 1: Get Dark Channel
    dark_channel = get_dark_channel(hazy_image_resized, WINDOW_SIZE)
    
    # Step 2: Estimate Atmospheric Light
    A = estimate_atmospheric_light(hazy_image_resized, dark_channel)
    print(f"Atmospheric Light (A): {A}")
    print(f"A shape: {A.shape}, A dtype: {A.dtype}")
    
    # Step 3: Estimate Transmission
    transmission = estimate_transmission(hazy_image_resized, A, WINDOW_SIZE, OMEGA)
    print(f"Raw Transmission - min: {transmission.min():.4f}, max: {transmission.max():.4f}, mean: {transmission.mean():.4f}")
    
    # Step 3.5: Refine Transmission Map using Guided Filter (NEW!)
    print("Refining transmission map with Guided Filter...")
    refined_transmission = guided_filter_refinement(
        transmission, hazy_image_resized, GUIDED_RADIUS, GUIDED_EPSILON
    )
    print(f"Refined Transmission - min: {refined_transmission.min():.4f}, max: {refined_transmission.max():.4f}, mean: {refined_transmission.mean():.4f}")
    
    # Step 4: Restore Image using refined transmission
    restored_image = restore_image(hazy_image_resized, refined_transmission, A, EPSILON)
    
    print("Dehazing complete.")

    # --- 5. Save Results ---
    print("Saving output images...")
    save_image(os.path.join(OUTPUT_DIR, 'hazy_resized.png'), hazy_image_resized)
    save_image(os.path.join(OUTPUT_DIR, 'dark_channel.png'), dark_channel)
    save_image(os.path.join(OUTPUT_DIR, 'transmission_map_raw.png'), transmission)
    save_image(os.path.join(OUTPUT_DIR, 'transmission_map_refined.png'), refined_transmission)
    save_image(os.path.join(OUTPUT_DIR, 'restored_image.png'), restored_image)
    print("Output images saved.")

    # --- 6. Display Results ---
    print("Displaying results...")
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    
    axes[0, 0].imshow(cv2.cvtColor(hazy_image_resized, cv2.COLOR_BGR2RGB))
    axes[0, 0].set_title('Resized Hazy Image')
    axes[0, 0].axis('off')

    axes[0, 1].imshow(dark_channel, cmap='gray')
    axes[0, 1].set_title('Dark Channel')
    axes[0, 1].axis('off')

    axes[1, 0].imshow(transmission, cmap='gray')
    axes[1, 0].set_title('Transmission Map')
    axes[1, 0].axis('off')

    axes[1, 1].imshow(cv2.cvtColor(restored_image, cv2.COLOR_BGR2RGB))
    axes[1, 1].set_title('Restored Image')
    axes[1, 1].axis('off')

    plt.tight_layout()
    plt.show()
    print("Done.")

if __name__ == '__main__':
    main()
