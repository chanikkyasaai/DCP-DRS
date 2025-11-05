"""
Configuration and constants for the Dark Channel Prior (DCP) Image Dehazing Model.
"""

# Constants for the Dark Channel Prior (DCP) Algorithm
H = 300  # Fixed height for demonstration resize
W = 400  # Fixed width for demonstration resize
EPSILON = 0.0001  # Epsilon for transmission map calculation to avoid division by zero
OMEGA = 0.99  # Omega for transmission map calculation (higher = stronger dehazing)
WINDOW_SIZE = 15  # The patch size for local minimum calculation

# Guided Filter parameters for transmission map refinement
GUIDED_RADIUS = 30  # Large radius for smoothing haze while preserving edges
GUIDED_EPSILON = 0.0001  # Small value for edge preservation (regularization)

OUTPUT_DIR = 'output/'
DATA_DIR = 'data/'
HAZY_IMAGE_URL = 'https://onlinelibrary.wiley.com/cms/asset/aca3ca61-0f0b-42bc-b00c-1938efc7158d/mpe4945214-fig-0006a-m.jpg'
