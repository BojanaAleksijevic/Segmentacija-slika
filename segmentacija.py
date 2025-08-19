import tkinter as tk
from tkinter import filedialog, Scrollbar, Canvas, Frame
from PIL import Image, ImageTk
import cv2
import numpy as np
from skimage.filters import threshold_otsu

# ------------------ GLOBAL ------------------
current_file_path = None
update_job = None

# ------------------ FUNKCIJE ------------------

def movingthresh(image, n=30, K=0.9):
    image = np.array(image, dtype=np.float32) / 255.0
    image[1::2, :] = np.fliplr(image[1::2])
    flat_image = image.flatten()
    maf = np.ones(n) / n
    ma = np.convolve(flat_image, maf, mode='same')
    segmented = flat_image > K * ma
    segmented_image = segmented.reshape(image.shape)
    segmented_image[1::2, :] = np.fliplr(segmented_image[1::2])
    return (segmented_image * 255).astype(np.uint8)


def segment_image(image_path):
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError("Ne mogu da otvorim sliku. Proveri putanju.")
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # 1) Globalni prag
    t = global_slider.get()
    _, thresh_global = cv2.threshold(gray, t, 255, cv2.THRESH_BINARY)

    # 2) Otsu prag
    otsu_val = threshold_otsu(gray)
    _, thresh_otsu = cv2.threshold(gray, otsu_val, 255, cv2.THRESH_BINARY)

    # 3) Otsu nakon izglađivanja
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    otsu_val_blur = threshold_otsu(blurred)
    _, thresh_otsu_blur = cv2.threshold(blurred, otsu_val_blur, 255, cv2.THRESH_BINARY)

    # 4) Lokalni prag (adaptivni OpenCV)
    block = block_slider.get()
    c_val = c_slider.get()
    thresh_local = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
        cv2.THRESH_BINARY, block, c_val
    )

    # 5) Detekcija ivica (Sobel)
    sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
    sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
    sobel_edges = cv2.magnitude(sobelx, sobely)
    sobel_edges = np.uint8(sobel_edges / sobel_edges.max() * 255)

    results = {
        "Original": cv2.cvtColor(img, cv2.COLOR_BGR2RGB),
        "Globalni prag": thresh_global,
        "Otsu prag": thresh_otsu,
        "Otsu + Smoothing": thresh_otsu_blur,
        "Lokalni prag": thresh_local,
        "Sobel ivice": sobel_edges
    }
    return results


def display_results(results):
    for widget in result_frame.winfo_children():
        widget.destroy()

    max_width, max_height = 250, 250
    inner_frame = tk.Frame(result_frame)
    inner_frame.grid(row=0, column=0, pady=10)

    for i, (title, img) in enumerate(results.items()):
        if len(img.shape) == 2:
            pil_img = Image.fromarray(img)
        else:
            pil_img = Image.fromarray(img)

        pil_img.thumbnail((max_width, max_height))
        tk_img = ImageTk.PhotoImage(pil_img)

        frame = tk.Frame(inner_frame, bd=2, relief="groove")
        label_img = tk.Label(frame, image=tk_img)
        label_img.image = tk_img
        label_img.pack()
        label_title = tk.Label(frame, text=title)
        label_title.pack()
        frame.grid(row=i//3, column=i%3, padx=10, pady=10)

    inner_frame.update_idletasks()
    center_images(inner_frame)


def center_images(inner_frame):
    """Funkcija koja centrira grid unutar canvasa"""
    canvas_width = canvas.winfo_width()
    total_width = (250 + 20) * 3  # širina slike + razmak * 3 slike
    if total_width < canvas_width:
        inner_frame.grid_configure(padx=(canvas_width - total_width)//2)
    else:
        inner_frame.grid_configure(padx=0)


def apply_changes():
    if current_file_path:
        results = segment_image(current_file_path)
        display_results(results)




def open_file():
    global current_file_path
    file_path = filedialog.askopenfilename(
        filetypes=[("Image files", "*.jpg *.png *.jpeg *.bmp *.tif")]
    )
    if file_path:
        current_file_path = file_path
        apply_changes()


def schedule_update(*args):
    global update_job
    if update_job is not None:
        window.after_cancel(update_job)
    update_job = window.after(200, apply_changes)


# ------------------ TKINTER GUI ------------------
window = tk.Tk()
window.title("Segmentacija Slika")

title_label = tk.Label(window, text="Segmentacija slika", font=("Arial", 16, "bold"))
title_label.pack(pady=(20,10))
instr_label = tk.Label(window, text="Kliknite na dugme ispod da odaberete sliku", font=("Arial", 12))
instr_label.pack(pady=(0,20))

btn_open = tk.Button(window, text="Otvori sliku", command=open_file,
                     width=25, height=2, bg="green", fg="white", font=("Arial", 12, "bold"))
btn_open.pack(pady=10)

control_frame = tk.Frame(window)
control_frame.pack(pady=12)

global_slider = tk.Scale(
    control_frame, from_=0, to=255, resolution=1,
    orient='horizontal', label='Globalni prag',
    command=schedule_update
)
global_slider.set(127)
global_slider.grid(row=0, column=1, padx=10)

block_slider = tk.Scale(
    control_frame, from_=3, to=101, resolution=2,
    orient='horizontal', label='Blok (lokalni prag)',
    command=schedule_update
)
block_slider.set(35)
block_slider.grid(row=0, column=2, padx=10)

c_slider = tk.Scale(
    control_frame, from_=-50, to=50, resolution=1,
    orient='horizontal', label='Offset C',
    command=schedule_update
)
c_slider.set(10)
c_slider.grid(row=0, column=3, padx=10)

# Scrollable frame za rezultate
canvas = Canvas(window, width=920, height=500)
scrollbar = Scrollbar(window, orient="vertical", command=canvas.yview)
scrollable_frame = Frame(canvas)

scrollable_frame.bind(
    "<Configure>",
    lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
)

canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
canvas.configure(yscrollcommand=scrollbar.set)

canvas.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")
canvas.bind("<Configure>", lambda e: apply_changes())

result_frame = scrollable_frame

# ------------------ START ------------------
window.mainloop()
