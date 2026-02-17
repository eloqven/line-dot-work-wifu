import cv2
import numpy as np
from PIL import Image

# =========================
# Adjustable Parameters
# =========================
INPUT_IMAGE = "face-swap.png"          # Your input file
OUTPUT_IMAGE = "output_line_dotwork2.png"  # Output file
EDGE_LOW_THRESHOLD = 80            # Canny edge detection low threshold
EDGE_HIGH_THRESHOLD = 150          # Canny edge detection high threshold
STIPPLE_BLEND = 0.2                # Noise intensity for dot work (0.0 to 1.0)
STIPPLE_THRESHOLD = 128            # Threshold for dots (0-255)
# =========================

def photo_to_line_and_dotwork(input_path, output_path,
                              edge_low=80, edge_high=150,
                              stipple_blend=0.2, stipple_thresh=128):
    # Load the image
    img = cv2.imread(input_path)
    if img is None:
        raise FileNotFoundError(f"Could not open {input_path}")

    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Boost contrast
    gray = cv2.equalizeHist(gray)

    # Detect edges (like ink outlines)
    edges = cv2.Canny(gray, edge_low, edge_high)

    # Invert edges (so black lines on white)
    edges_inv = cv2.bitwise_not(edges)

    # --- DOT WORK (stippling simulation) ---
    noise = np.random.randint(0, 256, gray.shape, dtype='uint8')
    stipple = cv2.addWeighted(gray, 1 - stipple_blend, noise, stipple_blend, 0)

    # Threshold for high contrast dots
    _, stipple_bw = cv2.threshold(stipple, stipple_thresh, 255, cv2.THRESH_BINARY)

    # Combine stippling and edges
    final = cv2.bitwise_and(stipple_bw, edges_inv)

    # Save as PNG
    Image.fromarray(final).save(output_path)
    print(f"✅ Saved line + dotwork art to {output_path}")


# Run the converter with adjustable params
photo_to_line_and_dotwork(INPUT_IMAGE, OUTPUT_IMAGE,
                          EDGE_LOW_THRESHOLD, EDGE_HIGH_THRESHOLD,
                          STIPPLE_BLEND, STIPPLE_THRESHOLD)
