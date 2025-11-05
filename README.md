# 🌫️ DCP-DRS: Dark Channel Prior Dehazing & Restoration System

A comprehensive, production-ready Python implementation of the Dark Channel Prior (DCP) algorithm for single-image dehazing. This project includes both a command-line interface and an interactive Streamlit web application for removing atmospheric haze from images.

## ✨ Features

### Core Algorithm
- **Dark Channel Prior (DCP)**: State-of-the-art single-image dehazing technique
- **Guided Filter Refinement**: Edge-preserving smoothing to eliminate halo artifacts
- **Atmospheric Light Estimation**: Robust detection of ambient atmospheric conditions
- **Transmission Map Refinement**: Advanced filtering for high-quality restoration

### User Interfaces
- **Command-Line Pipeline**: `main_dehazing.py` for batch processing
- **Web Interface**: Interactive Streamlit application with real-time parameter adjustment
- **Visual Outputs**: Dark channel maps, transmission maps, and restored images

### Parameter Control
- **Omega (ω) Adjustment**: 0.85–1.0 for dehazing strength control
- **Guided Filter Tuning**: Radius and epsilon parameters for edge preservation
- **Window Size Configuration**: Customizable patch size for dark channel calculation

## 📋 Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [Project Structure](#project-structure)
- [Usage](#usage)
  - [Command-Line Interface](#command-line-interface)
  - [Web Interface](#web-interface)
- [Mathematical Foundation](#mathematical-foundation)
- [Configuration](#configuration)
- [Intermediate Visualizations](#intermediate-visualizations)
- [API Reference](#api-reference)
- [License](#license)
- [Credits](#credits)

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- pip or conda package manager

### Step 1: Clone the Repository
```bash
git clone https://github.com/chanikkyasaai/DCP-DRS.git
cd DCP-DRS
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

**Required Packages:**
- `opencv-python`: Image processing
- `numpy`: Numerical computations
- `requests`: Image downloading
- `matplotlib`: Visualization (CLI)
- `streamlit`: Web interface
- `pillow`: Image conversion

## ⚡ Quick Start

### Option 1: Command-Line Interface
```bash
python main_dehazing.py
```

**This will:**
1. Load a pre-downloaded hazy image from `data/`
2. Apply the DCP algorithm with Guided Filter refinement
3. Save results to `output/` directory
4. Display results using Matplotlib

### Option 2: Web Interface (Recommended)
```bash
streamlit run app_frontend.py
```

**Then:**
1. Open your browser to `http://localhost:8501`
2. Upload a hazy image
3. Adjust parameters using interactive sliders
4. View real-time results and download outputs

## 📁 Project Structure

```
DCP-DRS/
├── config.py                 # Configuration constants and parameters
├── data_utils.py            # Image loading, saving, and downloading utilities
├── dehazing_model.py        # Core DCP algorithm and Guided Filter implementation
├── main_dehazing.py         # Command-line execution script
├── app_frontend.py          # Streamlit web interface
├── requirements.txt         # Python dependencies
├── .gitignore              # Git ignore rules
├── README.md               # This file
├── data/                   # Input images directory
├── output/                 # Output images directory
└── LICENSE                 # Project license
```

## 📖 Usage

### Command-Line Interface

#### Basic Execution
```bash
python main_dehazing.py
```

#### Output Files
The script generates the following images in the `output/` directory:
- `hazy_resized.png`: Resized input hazy image
- `dark_channel.png`: Dark channel map
- `transmission_map_raw.png`: Raw transmission map (before refinement)
- `transmission_map_refined.png`: Refined transmission map (after Guided Filter)
- `restored_image.png`: Final dehazed image

#### Configuration
Edit `config.py` to adjust parameters:
```python
H = 300                      # Image height
W = 400                      # Image width
OMEGA = 0.99                # Dehazing strength (0.85-1.0)
WINDOW_SIZE = 15            # Dark channel patch size
GUIDED_RADIUS = 30          # Guided filter smoothing radius
GUIDED_EPSILON = 0.0001     # Edge preservation parameter
```

### Web Interface (Streamlit)

#### Launch
```bash
streamlit run app_frontend.py
```

#### Features
1. **Image Upload**: Drag-and-drop or browse JPG, PNG, BMP files
2. **Parameter Sliders**:
   - Omega (ω): Dehazing strength
   - Window Size: Dark channel patch size
   - Guided Filter Radius: Smoothing intensity
   - Guided Filter Epsilon: Edge preservation
3. **Real-Time Processing**: Instant results with progress indicators
4. **Intermediate Maps**: View Dark Channel and Transmission Maps
5. **Download Options**: Save restored image, dark channel, and transmission maps

#### Interface Sections
- **Sidebar**: Parameter controls and image information
- **Results**: Original vs. Restored images side-by-side
- **Intermediate Maps**: Educational visualization of algorithm steps
- **Downloads**: Export all processed images as PNG files

## 🧮 Mathematical Foundation

### Atmospheric Scattering Model
The core equation used in image dehazing:

$$I(x) = J(x)t(x) + A(1-t(x))$$

Where:
- $I(x)$ = Observed hazy image
- $J(x)$ = Scene radiance (dehazed image)
- $t(x)$ = Transmission map
- $A$ = Atmospheric light

### Dark Channel Prior
Most natural outdoor images contain pixels with very low intensity in at least one color channel:

$$J^{dark}(x) = \min_{y \in \Omega(x)} \min_{c \in \{R,G,B\}} J^c(y) \approx 0$$

### Transmission Estimation
$$t(x) = 1 - \omega \cdot \text{DC}_{norm}(x)$$

Where $\omega$ is the dehazing strength parameter.

### Guided Filter Refinement
The Guided Filter produces a smooth transmission map while preserving edges:

\[
\text{Refined}_t = \text{mean}_a \cdot \text{Guide} + \text{mean}_b
\]


This eliminates halo artifacts at object boundaries.

## ⚙️ Configuration

### Default Parameters
All parameters are defined in `config.py`:

```python
# Image dimensions
H = 300                      # Height (pixels)
W = 400                      # Width (pixels)

# DCP Algorithm
EPSILON = 0.0001            # Numerical stability parameter
OMEGA = 0.99                # Dehazing strength (0.85-1.0, higher = stronger)
WINDOW_SIZE = 15            # Local patch size for dark channel

# Guided Filter Refinement
GUIDED_RADIUS = 30          # Filter radius (10-60, larger = smoother)
GUIDED_EPSILON = 0.0001     # Edge preservation (smaller = better edge preservation)

# Directories
OUTPUT_DIR = 'output/'      # Results output directory
DATA_DIR = 'data/'          # Input data directory
```

### Parameter Tuning Guide

| Parameter | Range | Effect |
|-----------|-------|--------|
| Omega (ω) | 0.85-1.0 | Higher = stronger haze removal; lower = preserves more haze |
| Window Size | 5-25 | Larger = smoother dark channel; smaller = more detail |
| Guided Radius | 10-60 | Larger = smoother transmission; smaller = preserves detail |
| Guided Epsilon | 0.00001-0.001 | Smaller = better edge preservation; larger = smoother result |

## 🔬 Intermediate Visualizations

### Dark Channel Map
Shows regions of low intensity across color channels. Dark areas indicate haze-free regions.

### Raw Transmission Map
Blocky map showing light transmission before refinement. May exhibit artifacts at object boundaries.

### Refined Transmission Map
Smoothed transmission map after Guided Filter. Eliminates halos and improves visual quality.

## 📚 API Reference

### `dehazing_model.py`

#### `get_dark_channel(image, window_size)`
Calculates the dark channel of an image using morphological erosion.

```python
dark_channel = get_dark_channel(hazy_image, window_size=15)
```

#### `estimate_atmospheric_light(image, dark_channel)`
Estimates atmospheric light from the darkest pixels in the image.

```python
A = estimate_atmospheric_light(hazy_image, dark_channel)
```

#### `estimate_transmission(image, A, window_size, omega)`
Estimates the transmission map from the image and atmospheric light.

```python
transmission = estimate_transmission(hazy_image, A, window_size=15, omega=0.99)
```

#### `guided_filter_refinement(transmission_map, guide_image, radius, epsilon)`
Refines the transmission map using Guided Filter for edge preservation.

```python
refined_transmission = guided_filter_refinement(
    transmission, hazy_image, radius=30, epsilon=0.0001
)
```

#### `restore_image(image, t, A, epsilon)`
Applies the atmospheric scattering model to restore the dehazed image.

```python
restored = restore_image(hazy_image, refined_transmission, A, epsilon=0.0001)
```

### `data_utils.py`

#### `load_image(path)`
Loads an image and normalizes to float32 in range [0, 1].

```python
image = load_image('path/to/image.jpg')
```

#### `save_image(path, image_array)`
Saves an image array to disk, converting from [0, 1] to uint8 [0, 255].

```python
save_image('path/to/output.png', restored_image)
```

#### `download_image(url, destination_path)`
Downloads an image from a URL and saves it locally.

```python
download_image('https://example.com/hazy.jpg', 'data/hazy.jpg')
```

## 🎯 Best Practices

1. **Image Quality**: Use high-resolution images for best results
2. **Parameter Tuning**: Start with default values; adjust based on visual results
3. **Edge Cases**: 
   - Extremely foggy images may require higher omega values
   - Images with fine details benefit from smaller window sizes
4. **GPU Acceleration**: Consider using GPU-accelerated OpenCV for large batches
5. **Batch Processing**: Use shell scripts to process multiple images

## 🐛 Troubleshooting

### Issue: Over-dehazing (too bright)
**Solution**: Reduce omega value in `config.py` (try 0.95 instead of 0.99)

### Issue: Halo artifacts around objects
**Solution**: Increase guided filter radius (try 40-50 instead of 30)

### Issue: Image too dark
**Solution**: Increase omega value (try 0.99-1.0)

### Issue: Streamlit not loading
**Solution**: Install streamlit with `pip install streamlit --upgrade`

## 📊 Performance Notes

- **Processing Time**: ~0.5-2 seconds per image (depends on resolution)
- **Memory Usage**: ~100-500 MB (depends on image size)
- **Supported Formats**: JPG, PNG, BMP
- **Recommended Image Size**: 300×400 to 1920×1080 pixels

## 📝 License

This project is released under the MIT License. See LICENSE file for details.

## 🙏 Credits

**Crafted by**: [chane](https://github.com/chanikkyasaai)

**Project Repository**: https://github.com/chanikkyasaai/DCP-DRS

### References

- He, K., Sun, J., & Tang, X. (2009). "Single Image Haze Removal using Dark Channel Prior"
- Kaiming He's Original Implementation: [MATLAB Code](https://github.com/scutan/DehazeNet)
- Guided Filter: He, K., Sun, J., & Tang, X. (2013). "Guided Image Filtering"

### Acknowledgments

- OpenCV community for image processing libraries
- Streamlit team for the web framework
- NumPy and SciPy communities for numerical computing

---

**Version**: 1.0.0  
**Last Updated**: November 2025  
**Status**: Production Ready ✅

For issues, feature requests, or contributions, please visit the [GitHub repository](https://github.com/chanikkyasaai/DCP-DRS).
