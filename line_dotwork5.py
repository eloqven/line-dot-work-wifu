import cv2
import numpy as np
from PIL import Image, ImageTk
import tkinter as tk
from tkinter import filedialog

# =========================
# Default Parameters
# =========================
EDGE_LOW = 200
EDGE_HIGH = 400
STIPPLE_BLEND = 0.1
STIPPLE_THRESHOLD = 256
PREVIEW_MAX_SIZE = 460  # Max width or height for preview
# =========================

# Global toggle state
use_color = True

# --- Function to convert image ---
def convert_image(img_path, edge_low, edge_high, stipple_blend, stipple_thresh, add_color=True):
    img = cv2.imread(img_path)
    if img is None:
        return None

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = cv2.equalizeHist(gray)

    edges = cv2.Canny(gray, edge_low, edge_high)
    edges_inv = cv2.bitwise_not(edges)

    noise = np.random.randint(0, 256, gray.shape, dtype='uint8')
    stipple = cv2.addWeighted(gray, 1 - stipple_blend, noise, stipple_blend, 0)
    _, stipple_bw = cv2.threshold(stipple, stipple_thresh, 255, cv2.THRESH_BINARY)

    final = cv2.bitwise_and(stipple_bw, edges_inv)

    if add_color:
        h, w = final.shape
        color_layer = np.zeros((h, w, 3), dtype=np.uint8)
        color_layer[:, :] = (180, 100, 180)  # mauve (BGR)
        green_layer = np.full((h, w, 3), (50, 150, 50), dtype=np.uint8)  # soft green

        colored = cv2.cvtColor(final, cv2.COLOR_GRAY2BGR)
        colored = cv2.addWeighted(colored, 0.7, green_layer, 0.3, 0)
        colored = cv2.addWeighted(colored, 0.8, color_layer, 0.2, 0)
        return colored
    else:
        return cv2.cvtColor(final, cv2.COLOR_GRAY2BGR)

# --- GUI ---
def load_image():
    global img_path
    img_path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.png *.jpeg")])
    if img_path:
        update_preview()

def update_preview():
    global img_path, use_color
    if not img_path:
        return
    edge_low = int(edge_low_slider.get())
    edge_high = int(edge_high_slider.get())
    stipple_blend = stipple_blend_slider.get()
    stipple_thresh = int(stipple_thresh_slider.get())

    final = convert_image(img_path, edge_low, edge_high, stipple_blend, stipple_thresh, add_color=use_color)
    if final is not None:
        im_pil = Image.fromarray(final)

        # Resize while keeping aspect ratio
        w, h = im_pil.size
        scale = min(PREVIEW_MAX_SIZE / w, PREVIEW_MAX_SIZE / h)
        new_w, new_h = int(w * scale), int(h * scale)
        im_pil = im_pil.resize((new_w, new_h))

        im_tk = ImageTk.PhotoImage(im_pil)
        preview_label.config(image=im_tk)
        preview_label.image = im_tk

def save_image():
    global img_path, use_color
    if not img_path:
        return
    edge_low = int(edge_low_slider.get())
    edge_high = int(edge_high_slider.get())
    stipple_blend = stipple_blend_slider.get()
    stipple_thresh = int(stipple_thresh_slider.get())
    final = convert_image(img_path, edge_low, edge_high, stipple_blend, stipple_thresh, add_color=use_color)
    if final is not None:
        save_path = filedialog.asksaveasfilename(defaultextension=".png")
        if save_path:
            Image.fromarray(final).save(save_path)
            print(f"✅ Saved: {save_path}")

def toggle_color():
    global use_color
    use_color = not use_color
    update_preview()

# --- Main Window ---
img_path = None
root = tk.Tk()
root.title("Line + Dotwork Converter")

load_btn = tk.Button(root, text="Load Image", command=load_image)
load_btn.pack()

preview_label = tk.Label(root)
preview_label.pack()

# Sliders
edge_low_slider = tk.Scale(root, from_=0, to=200, label="Edge Low Threshold", orient=tk.HORIZONTAL, command=lambda x: update_preview())
edge_low_slider.set(EDGE_LOW)
edge_low_slider.pack(fill="x")

edge_high_slider = tk.Scale(root, from_=0, to=300, label="Edge High Threshold", orient=tk.HORIZONTAL, command=lambda x: update_preview())
edge_high_slider.set(EDGE_HIGH)
edge_high_slider.pack(fill="x")

stipple_blend_slider = tk.Scale(root, from_=0.0, to=1.0, resolution=0.01, label="Stipple Blend", orient=tk.HORIZONTAL, command=lambda x: update_preview())
stipple_blend_slider.set(STIPPLE_BLEND)
stipple_blend_slider.pack(fill="x")

stipple_thresh_slider = tk.Scale(root, from_=0, to=255, label="Stipple Threshold", orient=tk.HORIZONTAL, command=lambda x: update_preview())
stipple_thresh_slider.set(STIPPLE_THRESHOLD)
stipple_thresh_slider.pack(fill="x")

# Toggle color button
toggle_btn = tk.Button(root, text="Toggle Color / B&W", command=toggle_color)
toggle_btn.pack()

save_btn = tk.Button(root, text="Save Image", command=save_image)
save_btn.pack()

root.mainloop()
