"""
Streamlit Web Interface for Dark Channel Prior (DCP) Image Dehazing System.
This frontend integrates with the existing backend modules to provide an interactive web application.
"""
import streamlit as st
import cv2
import numpy as np
from PIL import Image
import io

# Import backend functions
from config import H, W, WINDOW_SIZE, GUIDED_RADIUS, GUIDED_EPSILON
from data_utils import save_image
from dehazing_model import (
    get_dark_channel,
    estimate_atmospheric_light,
    estimate_transmission,
    guided_filter_refinement,
    restore_image
)

# Page configuration
st.set_page_config(
    page_title="DCP Haze Removal System",
    page_icon="🌫️",
    layout="wide"
)

def load_uploaded_image(uploaded_file):
    """
    Load an uploaded image file and convert it to OpenCV format (float32, [0, 1]).
    
    Args:
        uploaded_file: Streamlit UploadedFile object
        
    Returns:
        np.ndarray: Loaded and normalized image in BGR format
    """
    # Read the uploaded file as bytes
    file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
    
    # Decode the image using OpenCV
    image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
    
    # Convert to float32 and normalize to [0, 1]
    return image.astype(np.float32) / 255.0

def process_image(image, omega, window_size, guided_radius, guided_epsilon, epsilon=0.0001):
    """
    Process the hazy image using the DCP algorithm with Guided Filter refinement.
    
    Args:
        image (np.ndarray): Input hazy image
        omega (float): Omega parameter for transmission estimation
        window_size (int): Window size for dark channel calculation
        guided_radius (int): Radius for guided filter
        guided_epsilon (float): Epsilon for guided filter edge preservation
        epsilon (float): Small value to avoid division by zero
        
    Returns:
        tuple: (restored_image, dark_channel, raw_transmission, refined_transmission, atmospheric_light)
    """
    # Resize image according to config
    resized_image = cv2.resize(image, (W, H))
    
    # Step 1: Get Dark Channel
    dark_channel = get_dark_channel(resized_image, window_size)
    
    # Step 2: Estimate Atmospheric Light
    A = estimate_atmospheric_light(resized_image, dark_channel)
    
    # Step 3: Estimate Transmission (Raw)
    transmission_raw = estimate_transmission(resized_image, A, window_size, omega)
    
    # Step 4: Refine Transmission using Guided Filter
    transmission_refined = guided_filter_refinement(
        transmission_raw, resized_image, guided_radius, guided_epsilon
    )
    
    # Step 5: Restore Image using refined transmission
    restored_image = restore_image(resized_image, transmission_refined, A, epsilon)
    
    return restored_image, dark_channel, transmission_raw, transmission_refined, A

def bgr_to_rgb(image):
    """Convert BGR image to RGB for display."""
    return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

def normalize_for_display(image):
    """Normalize image to [0, 255] uint8 for display."""
    return (image * 255.0).clip(0, 255).astype(np.uint8)

# Main Application
def main():
    # Header
    st.title("🌫️ DCP Haze Removal System")
    st.markdown("### Dark Channel Prior Image Dehazing Application")
    st.markdown("Upload a hazy image and adjust parameters to remove atmospheric haze using the Dark Channel Prior algorithm.")
    
    # Sidebar for controls
    st.sidebar.header("⚙️ Configuration")
    
    # File uploader
    uploaded_file = st.sidebar.file_uploader(
        "Upload Hazy Image",
        type=["jpg", "jpeg", "png", "bmp"],
        help="Upload an image affected by haze or fog"
    )
    
    # Omega slider
    omega = st.sidebar.slider(
        "Omega (ω) - Dehazing Strength",
        min_value=0.85,
        max_value=1.0,
        value=0.97,
        step=0.01,
        help="Higher values = stronger haze removal. Range: 0.85 to 1.0"
    )
    
    # Window size slider
    window_size = st.sidebar.slider(
        "Window Size - Dark Channel Patch",
        min_value=5,
        max_value=25,
        value=WINDOW_SIZE,
        step=2,
        help="Size of the local patch for dark channel calculation (must be odd)"
    )
    
    # Guided Filter parameters
    st.sidebar.markdown("---")
    st.sidebar.markdown("**🔧 Guided Filter Parameters**")
    
    guided_radius = st.sidebar.slider(
        "Guided Filter Radius",
        min_value=10,
        max_value=60,
        value=GUIDED_RADIUS,
        step=5,
        help="Radius for guided filter smoothing. Larger values = smoother transmission map"
    )
    
    guided_epsilon = st.sidebar.slider(
        "Guided Filter Epsilon",
        min_value=0.00001,
        max_value=0.001,
        value=GUIDED_EPSILON,
        step=0.00001,
        format="%.5f",
        help="Edge preservation parameter. Smaller values = better edge preservation"
    )
    
    # Checkbox for showing intermediate results
    show_intermediate = st.sidebar.checkbox(
        "Show Intermediate Maps",
        value=True,
        help="Display Dark Channel and Transmission Maps"
    )
    
    # Process button
    process_button = st.sidebar.button("🚀 Process Image", type="primary")
    
    # Main content area
    if uploaded_file is not None:
        # Load the uploaded image
        try:
            hazy_image = load_uploaded_image(uploaded_file)
            
            # Display original image info
            st.sidebar.success(f"✅ Image loaded: {uploaded_file.name}")
            st.sidebar.info(f"Original size: {hazy_image.shape[1]}x{hazy_image.shape[0]}")
            st.sidebar.info(f"Processing size: {W}x{H}")
            
            if process_button:
                # Show processing spinner
                with st.spinner("Processing image with DCP algorithm and Guided Filter..."):
                    # Process the image
                    restored_image, dark_channel, transmission_raw, transmission_refined, A = process_image(
                        hazy_image, omega, window_size, guided_radius, guided_epsilon
                    )
                
                # Display atmospheric light info
                st.sidebar.markdown("---")
                st.sidebar.markdown("**📊 Processing Results**")
                st.sidebar.markdown("**Atmospheric Light (A):**")
                st.sidebar.code(f"B: {A[0]:.4f}\nG: {A[1]:.4f}\nR: {A[2]:.4f}")
                st.sidebar.markdown(f"**Raw Transmission:**")
                st.sidebar.code(f"Min: {transmission_raw.min():.4f}\nMax: {transmission_raw.max():.4f}\nMean: {transmission_raw.mean():.4f}")
                st.sidebar.markdown(f"**Refined Transmission:**")
                st.sidebar.code(f"Min: {transmission_refined.min():.4f}\nMax: {transmission_refined.max():.4f}\nMean: {transmission_refined.mean():.4f}")
                
                # Main Results Section
                st.header("📊 Results")
                
                # Display original and restored images side by side
                col1, col2 = st.columns(2)
                
                with col1:
                    st.subheader("Original Hazy Image")
                    resized_hazy = cv2.resize(hazy_image, (W, H))
                    st.image(
                        bgr_to_rgb(normalize_for_display(resized_hazy)),
                        caption="Input Hazy Image",
                        use_container_width=True
                    )
                
                with col2:
                    st.subheader("Restored Image")
                    st.image(
                        bgr_to_rgb(normalize_for_display(restored_image)),
                        caption=f"Dehazed Image (ω={omega})",
                        use_container_width=True
                    )
                
                # Intermediate Maps Section
                if show_intermediate:
                    st.markdown("---")
                    st.header("🔬 Intermediate Processing Maps")
                    st.markdown("These maps provide insight into how the Dark Channel Prior algorithm with Guided Filter refinement works.")
                    
                    # First row: Dark Channel and Raw Transmission
                    col3, col4 = st.columns(2)
                    
                    with col3:
                        st.subheader("Dark Channel Map")
                        st.image(
                            normalize_for_display(dark_channel),
                            caption="Dark Channel - Shows haze-free regions (darker = less haze)",
                            width="stretch",
                            clamp=True
                        )
                    
                    with col4:
                        st.subheader("Raw Transmission Map")
                        st.image(
                            normalize_for_display(transmission_raw),
                            caption="Raw Transmission - Before guided filter (notice blocky artifacts)",
                            width="stretch",
                            clamp=True
                        )
                    
                    # Second row: Refined Transmission (full width for emphasis)
                    st.markdown("### ✨ Refined Transmission Map (After Guided Filter)")
                    col_refined = st.columns([1, 2, 1])
                    with col_refined[1]:
                        st.image(
                            normalize_for_display(transmission_refined),
                            caption="Refined Transmission - Smoothed with edge preservation (eliminates halos)",
                            width="stretch",
                            clamp=True
                        )
                
                # Download section
                st.markdown("---")
                st.header("💾 Download Results")
                
                col5, col6, col7, col8 = st.columns(4)
                
                with col5:
                    # Convert restored image to bytes for download
                    restored_rgb = bgr_to_rgb(normalize_for_display(restored_image))
                    restored_pil = Image.fromarray(restored_rgb)
                    buf = io.BytesIO()
                    restored_pil.save(buf, format="PNG")
                    byte_im = buf.getvalue()
                    
                    st.download_button(
                        label="⬇️ Restored Image",
                        data=byte_im,
                        file_name="restored_image.png",
                        mime="image/png"
                    )
                
                with col6:
                    # Dark channel download
                    dark_pil = Image.fromarray(normalize_for_display(dark_channel))
                    buf_dark = io.BytesIO()
                    dark_pil.save(buf_dark, format="PNG")
                    byte_dark = buf_dark.getvalue()
                    
                    st.download_button(
                        label="⬇️ Dark Channel",
                        data=byte_dark,
                        file_name="dark_channel.png",
                        mime="image/png"
                    )
                
                with col7:
                    # Raw transmission map download
                    trans_raw_pil = Image.fromarray(normalize_for_display(transmission_raw))
                    buf_trans_raw = io.BytesIO()
                    trans_raw_pil.save(buf_trans_raw, format="PNG")
                    byte_trans_raw = buf_trans_raw.getvalue()
                    
                    st.download_button(
                        label="⬇️ Raw Transmission",
                        data=byte_trans_raw,
                        file_name="transmission_raw.png",
                        mime="image/png"
                    )
                
                with col8:
                    # Refined transmission map download
                    trans_refined_pil = Image.fromarray(normalize_for_display(transmission_refined))
                    buf_trans_refined = io.BytesIO()
                    trans_refined_pil.save(buf_trans_refined, format="PNG")
                    byte_trans_refined = buf_trans_refined.getvalue()
                    
                    st.download_button(
                        label="⬇️ Refined Transmission",
                        data=byte_trans_refined,
                        file_name="transmission_refined.png",
                        mime="image/png"
                    )
                
                st.success("✅ Processing complete! Halo artifacts eliminated with Guided Filter.")
                
        except Exception as e:
            st.error(f"❌ Error processing image: {str(e)}")
            st.exception(e)
    
    else:
        # Instructions when no image is uploaded
        st.info("👈 Please upload a hazy image using the sidebar to begin.")
        
        # Display sample instructions
        st.markdown("---")
        st.header("📖 How to Use")
        st.markdown("""
        1. **Upload Image**: Click "Browse files" in the sidebar and select a hazy image
        2. **Adjust Parameters**: 
           - **Omega (ω)**: Controls dehazing strength (higher = stronger removal)
           - **Window Size**: Size of local patch for dark channel calculation
        3. **Process**: Click the "Process Image" button
        4. **View Results**: Compare original and restored images side-by-side
        5. **Download**: Save the processed images to your device
        
        ### About Dark Channel Prior (DCP)
        The Dark Channel Prior is a powerful image dehazing technique based on the observation that 
        most local patches in haze-free outdoor images contain pixels with very low intensity in at 
        least one color channel.
        
        **Mathematical Formula:**
        
        The atmospheric scattering model:
        $$I(x) = J(x)t(x) + A(1-t(x))$$
        
        Where:
        - $I(x)$ is the observed hazy image
        - $J(x)$ is the scene radiance (dehazed image)
        - $t(x)$ is the transmission map
        - $A$ is the atmospheric light
        """)
        
        st.markdown("---")
        st.markdown("**Built with:** Python, OpenCV, NumPy, Streamlit")

if __name__ == "__main__":
    main()
