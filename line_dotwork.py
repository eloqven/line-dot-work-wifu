import cv2
import numpy as np
from PIL import Image

def photo_to_line_and_dotwork(input_path, output_path):
    # Load the image
    img = cv2.imread(input_path)

    if img is None:
        raise FileNotFoundError(f"Could not open {input_path}")

    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Boost contrast
    gray = cv2.equalizeHist(gray)

    # Detect edges (like ink outlines)
    edges = cv2.Canny(gray, 80, 150)

    # Invert edges (so black lines on white)
    edges_inv = cv2.bitwise_not(edges)

    # --- DOT WORK (stippling simulation) ---
    # Create random noise
    noise = np.random.randint(0, 256, gray.shape, dtype='uint8')

    # Blend grayscale + noise
    stipple = cv2.addWeighted(gray, 0.8, noise, 0.2, 0)

    # Threshold for high contrast dots
    _, stipple_bw = cv2.threshold(stipple, 128, 255, cv2.THRESH_BINARY)

    # Combine stippling and edges
    final = cv2.bitwise_and(stipple_bw, edges_inv)

    # Save as PNG
    Image.fromarray(final).save(output_path)
    print(f"✅ Saved line + dotwork art to {output_path}")


# Example usage:
# Replace "input.jpg" with your file name
photo_to_line_and_dotwork("face-swap.png", "output_line_dotwork.png")
