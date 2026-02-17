import cv2
import numpy as np
from PIL import Image, ImageTk
import tkinter as tk
from tkinter import filedialog
import os
# =========================
# Default Parameters
# =========================
img_path = None
EDGE_LOW = 20
EDGE_HIGH = 400
STIPPLE_BLEND = 0.4
STIPPLE_THRESHOLD = 250
PREVIEW_MAX_SIZE = 420  # Large preview, but scrollable
# =========================

# Global toggle state
use_color = True
img_path = None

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

from tkinter import messagebox  # add at the top with other imports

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
        # ensure outputs folder exists (next to the script)
        output_dir = os.path.join(os.path.dirname(__file__), "outputs")
        os.makedirs(output_dir, exist_ok=True)

        # base filename without extension
        base_name = os.path.splitext(os.path.basename(img_path))[0]
        save_name = f"{base_name}_dotwork.png"
        save_path = os.path.join(output_dir, save_name)

        # if file exists, add counter suffix
        counter = 1
        while os.path.exists(save_path):
            save_name = f"{base_name}_dotwork_{counter}.png"
            save_path = os.path.join(output_dir, save_name)
            counter += 1

        Image.fromarray(final).save(save_path)

        # popup message showing full path
        messagebox.showinfo("Saved!", f"✅ Saved automatically:\n{save_path}")
        print(f"✅ Saved automatically to: {save_path}")

def toggle_color():
    global use_color
    use_color = not use_color
    update_preview()

# --- Main Window ---
root = tk.Tk()
root.title("Line + Dotwork Converter")

# === Top zone: scrollable preview ===
canvas = tk.Canvas(root, height=PREVIEW_MAX_SIZE)
scroll_y = tk.Scrollbar(root, orient="vertical", command=canvas.yview)
frame = tk.Frame(canvas)

frame.bind(
    "<Configure>",
    lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
)

canvas.create_window((0, 0), window=frame, anchor="nw")
canvas.configure(yscrollcommand=scroll_y.set)

canvas.pack(side="top", fill="both", expand=True)
scroll_y.pack(side="right", fill="y")

# Inside preview frame
load_btn = tk.Button(frame, text="Load Image", command=load_image)
load_btn.pack()

preview_label = tk.Label(frame)
preview_label.pack()

# === Bottom zone: full-width sliders ===
sliders_frame = tk.Frame(root)
sliders_frame.pack(side="bottom", fill="x", expand=False, pady=10)

edge_low_slider = tk.Scale(sliders_frame, from_=0, to=200, label="Edge Low Threshold", orient=tk.HORIZONTAL, command=lambda x: update_preview())
edge_low_slider.set(EDGE_LOW)
edge_low_slider.pack(fill="x", expand=True)

edge_high_slider = tk.Scale(sliders_frame, from_=0, to=300, label="Edge High Threshold", orient=tk.HORIZONTAL, command=lambda x: update_preview())
edge_high_slider.set(EDGE_HIGH)
edge_high_slider.pack(fill="x", expand=True)

stipple_blend_slider = tk.Scale(sliders_frame, from_=0.0, to=1.0, resolution=0.01, label="Stipple Blend", orient=tk.HORIZONTAL, command=lambda x: update_preview())
stipple_blend_slider.set(STIPPLE_BLEND)
stipple_blend_slider.pack(fill="x", expand=True)

stipple_thresh_slider = tk.Scale(sliders_frame, from_=0, to=255, label="Stipple Threshold", orient=tk.HORIZONTAL, command=lambda x: update_preview())
stipple_thresh_slider.set(STIPPLE_THRESHOLD)
stipple_thresh_slider.pack(fill="x", expand=True)

# Buttons below sliders
btn_frame = tk.Frame(sliders_frame)
btn_frame.pack(fill="x", pady=5)

toggle_btn = tk.Button(btn_frame, text="Toggle Color / B&W", command=toggle_color)
toggle_btn.pack(side="left", padx=5)

save_btn = tk.Button(btn_frame, text="Save Image", command=save_image)
save_btn.pack(side="right", padx=5)


# # Scrollable canvas
# canvas = tk.Canvas(root)
# scroll_y = tk.Scrollbar(root, orient="vertical", command=canvas.yview)
# frame = tk.Frame(canvas)

# frame.bind(
#     "<Configure>",
#     lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
# )

# canvas.create_window((0, 0), window=frame, anchor="nw")
# canvas.configure(yscrollcommand=scroll_y.set)

# canvas.pack(side="left", fill="both", expand=True)
# scroll_y.pack(side="right", fill="y")

# # Widgets inside scrollable frame
# load_btn = tk.Button(frame, text="Load Image", command=load_image)
# load_btn.pack()

# preview_label = tk.Label(frame)
# preview_label.pack()

# edge_low_slider = tk.Scale(frame, from_=0, to=200, label="Edge Low Threshold", orient=tk.HORIZONTAL, command=lambda x: update_preview())
# edge_low_slider.set(EDGE_LOW)
# edge_low_slider.pack(fill="x", expand=True)

# edge_high_slider = tk.Scale(frame, from_=0, to=300, label="Edge High Threshold", orient=tk.HORIZONTAL, command=lambda x: update_preview())
# edge_high_slider.set(EDGE_HIGH)
# edge_high_slider.pack(fill="x", expand=True)

# stipple_blend_slider = tk.Scale(frame, from_=0.0, to=1.0, resolution=0.01, label="Stipple Blend", orient=tk.HORIZONTAL, command=lambda x: update_preview())
# stipple_blend_slider.set(STIPPLE_BLEND)
# stipple_blend_slider.pack(fill="x", expand=True)


# stipple_thresh_slider = tk.Scale(frame, from_=0, to=255, label="Stipple Threshold", orient=tk.HORIZONTAL, command=lambda x: update_preview())
# stipple_thresh_slider.set(STIPPLE_THRESHOLD)
# stipple_thresh_slider.pack(fill="x", expand=True)


# toggle_btn = tk.Button(frame, text="Toggle Color / B&W", command=toggle_color)
# toggle_btn.pack()

# save_btn = tk.Button(frame, text="Save Image", command=save_image)
# save_btn.pack()

root.mainloop()
