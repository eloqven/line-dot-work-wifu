import cv2
import numpy as np
from PIL import Image, ImageTk
import tkinter as tk
from tkinter import filedialog, messagebox
import os

# =========================
# Default Parameters
# =========================
img_path = None
EDGE_LOW = 20
EDGE_HIGH = 400
STIPPLE_BLEND = 0.4
STIPPLE_THRESHOLD = 250
PREVIEW_MAX_SIZE = 720  # Large preview, but scrollable
# =========================

# Global state
color_modes = ["bw", "green", "mauve", "sepia"]
current_mode_index = 0
img_path = None
current_zoom = 1.0
preview_image = None  # store full-res preview for zooming


# --- Function to convert image ---
def convert_image(img_path, edge_low, edge_high, stipple_blend, stipple_thresh, mode="bw"):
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

    if mode == "bw":
        return cv2.cvtColor(final, cv2.COLOR_GRAY2BGR)

    elif mode == "green":
        color_layer = np.full((*final.shape, 3), (50, 150, 50), dtype=np.uint8)  # soft green
        return cv2.addWeighted(cv2.cvtColor(final, cv2.COLOR_GRAY2BGR), 0.7, color_layer, 0.3, 0)

    elif mode == "mauve":
        color_layer = np.full((*final.shape, 3), (180, 100, 180), dtype=np.uint8)  # mauve
        return cv2.addWeighted(cv2.cvtColor(final, cv2.COLOR_GRAY2BGR), 0.7, color_layer, 0.3, 0)

    elif mode == "sepia":
        colored = cv2.cvtColor(final, cv2.COLOR_GRAY2BGR)
        sepia_filter = np.array([[0.272, 0.534, 0.131],
                                 [0.349, 0.686, 0.168],
                                 [0.393, 0.769, 0.189]])
        return cv2.transform(colored, sepia_filter)

    return cv2.cvtColor(final, cv2.COLOR_GRAY2BGR)
# --- Add pan handlers ---

pan_start = None  # global state

def start_pan(event):
    global pan_start
    pan_start = (event.x, event.y)

def do_pan(event):
    global pan_start
    if pan_start is None:
        return

    dx = event.x - pan_start[0]
    dy = event.y - pan_start[1]

    # Shift the canvas view by dx, dy
    canvas.xview_scroll(-dx, "units")
    canvas.yview_scroll(-dy, "units")

    pan_start = (event.x, event.y)


def load_image():
    global img_path
    img_path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.png *.jpeg")])
    if img_path:
        update_preview()


def update_preview():
    global img_path, preview_image, current_zoom, current_mode_index
    if not img_path:
        return
    edge_low = int(edge_low_slider.get())
    edge_high = int(edge_high_slider.get())
    stipple_blend = stipple_blend_slider.get()
    stipple_thresh = int(stipple_thresh_slider.get())

    mode = color_modes[current_mode_index]
    final = convert_image(img_path, edge_low, edge_high, stipple_blend, stipple_thresh, mode=mode)
    if final is not None:
        im_pil = Image.fromarray(final)

        # resize to fit preview window but keep aspect ratio
        w, h = im_pil.size
        scale = min(PREVIEW_MAX_SIZE / w, PREVIEW_MAX_SIZE / h, 1.0)
        new_w, new_h = int(w * scale), int(h * scale)
        preview_image = im_pil.resize((new_w, new_h), Image.LANCZOS)

        current_zoom = 1.0  # reset zoom
        show_zoomed()

    # update label with mode
    mode_label.config(text=f"Mode: {mode.upper()}")


def show_zoomed():
    """Render preview_image scaled by current_zoom"""
    global preview_image, current_zoom
    if preview_image is None:
        return

    w, h = preview_image.size
    zoom_w, zoom_h = int(w * current_zoom), int(h * current_zoom)

    zoomed = preview_image.resize((zoom_w, zoom_h), Image.LANCZOS)
    im_tk = ImageTk.PhotoImage(zoomed)
    preview_label.config(image=im_tk)
    preview_label.image = im_tk


def zoom(event):
    """Zoom in/out with mouse wheel"""
    global current_zoom
    if event.delta > 0:
        current_zoom *= 1.1
    else:
        current_zoom /= 1.1
    current_zoom = max(0.1, min(current_zoom, 10))  # clamp between 0.1x and 10x
    show_zoomed()


def save_image():
    global img_path, current_mode_index
    if not img_path:
        return
    edge_low = int(edge_low_slider.get())
    edge_high = int(edge_high_slider.get())
    stipple_blend = stipple_blend_slider.get()
    stipple_thresh = int(stipple_thresh_slider.get())
    mode = color_modes[current_mode_index]
    final = convert_image(img_path, edge_low, edge_high, stipple_blend, stipple_thresh, mode=mode)
    if final is not None:
        output_dir = os.path.join(os.path.dirname(__file__), "outputs")
        os.makedirs(output_dir, exist_ok=True)

        base_name = os.path.splitext(os.path.basename(img_path))[0]
        save_name = f"{base_name}_dotwork_{mode}.png"
        save_path = os.path.join(output_dir, save_name)

        counter = 1
        while os.path.exists(save_path):
            save_name = f"{base_name}_dotwork_{mode}_{counter}.png"
            save_path = os.path.join(output_dir, save_name)
            counter += 1

        Image.fromarray(final).save(save_path)
        messagebox.showinfo("Saved!", f"✅ Saved automatically:\n{save_path}")
        print(f"✅ Saved automatically to: {save_path}")


def toggle_color():
    global current_mode_index
    current_mode_index = (current_mode_index + 1) % len(color_modes)
    update_preview()


# --- Main Window ---
root = tk.Tk()
root.title("Line + Dotwork Converter")

# Scrollable canvas
canvas = tk.Canvas(root)
scroll_y = tk.Scrollbar(root, orient="vertical", command=canvas.yview)
frame = tk.Frame(canvas)

frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

canvas.create_window((0, 0), window=frame, anchor="nw")
canvas.configure(yscrollcommand=scroll_y.set)

canvas.pack(side="left", fill="both", expand=True)
scroll_y.pack(side="right", fill="y")



# Widgets inside scrollable frame
load_btn = tk.Button(frame, text="Load Image", command=load_image)
load_btn.pack()

preview_label = tk.Label(frame)
preview_label.pack()
preview_label.bind("<MouseWheel>", zoom)  # Windows/macOS
preview_label.bind("<Button-4>", lambda e: zoom(type("Event", (), {"delta": 120})))  # Linux scroll up
preview_label.bind("<Button-5>", lambda e: zoom(type("Event", (), {"delta": -120}))) # Linux scroll down
preview_label.bind("<ButtonPress-1>", start_pan)
preview_label.bind("<B1-Motion>", do_pan)

edge_low_slider = tk.Scale(frame, from_=0, to=200, label="Edge Low Threshold", orient=tk.HORIZONTAL, command=lambda x: update_preview())
edge_low_slider.set(EDGE_LOW)
edge_low_slider.pack(fill="x", expand=True)

edge_high_slider = tk.Scale(frame, from_=0, to=300, label="Edge High Threshold", orient=tk.HORIZONTAL, command=lambda x: update_preview())
edge_high_slider.set(EDGE_HIGH)
edge_high_slider.pack(fill="x", expand=True)

stipple_blend_slider = tk.Scale(frame, from_=0.0, to=1.0, resolution=0.01, label="Stipple Blend", orient=tk.HORIZONTAL, command=lambda x: update_preview())
stipple_blend_slider.set(STIPPLE_BLEND)
stipple_blend_slider.pack(fill="x", expand=True)

stipple_thresh_slider = tk.Scale(frame, from_=0, to=255, label="Stipple Threshold", orient=tk.HORIZONTAL, command=lambda x: update_preview())
stipple_thresh_slider.set(STIPPLE_THRESHOLD)
stipple_thresh_slider.pack(fill="x", expand=True)

toggle_btn = tk.Button(frame, text="Toggle Color / B&W", command=toggle_color)
toggle_btn.pack()

mode_label = tk.Label(frame, text="Mode: BW")
mode_label.pack()

save_btn = tk.Button(frame, text="Save Image", command=save_image)
save_btn.pack()




root.mainloop()

