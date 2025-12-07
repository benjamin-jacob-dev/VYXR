# ================================================
#   VYXR — Cyber Neon Engine
#   vyxr.art
# ================================================

import customtkinter as ctk
import cv2
import numpy as np
from PIL import Image, ImageTk
import os
from tkinter import filedialog, messagebox
import imageio.v3 as iio
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.colors import to_hex, hsv_to_rgb

# ────── PALETTE VYXR OFFICIELLE ──────
BLACK      = "#0A0A0F"
VYXR_CYAN  = "#00FFFF"
VYXR_MAG   = "#FF00AA"
VYXR_PURP  = "#8B00FF"
VYXR_DARK  = "#12121F"
ACCENT     = "#FF0066"

ctk.set_appearance_mode("dark")

class VYXR:
    def __init__(self):
        self.window = ctk.CTk()
        self.window.title("VYXR — Cyber Neon Engine")
        self.window.geometry("1550x1000")
        self.window.minsize(1350, 850)
        self.window.configure(fg_color=BLACK)

        self.original = None
        self.frame_count = 0
        self.current_c1 = "#00FFFF"
        self.current_c2 = "#FF00AA"

        self.all_styles = {
            "Synthwave King":     {"c1":"#FF00AA","c2":"#00FFFF","mode":"Pulse",      "int":16,"bloom":48},
            "Vice City":          {"c1":"#FF00AA","c2":"#00FFFF","mode":"Electric",   "int":13,"bloom":36},
            "Cyber Pulse":        {"c1":"#00FFFF","c2":"#0088FF","mode":"Pulse",      "int":11,"bloom":34},
            "Blood Glitch":       {"c1":"#FF0044","c2":"#660000","mode":"Glitch",     "int":14,"bloom":32},
            "Holo Dream":         {"c1":"#8B00FF","c2":"#FF66FF","mode":"Holographic","int":9, "bloom":30},
            "Inferno":            {"c1":"#FF3300","c2":"#FF8800","mode":"Electric",   "int":15,"bloom":42},
            "Toxic Waste":        {"c1":"#39FF14","c2":"#00FFAA","mode":"Pulse",      "int":12,"bloom":38},
            "Ice Queen":          {"c1":"#00DDEE","c2":"#88FFFF","mode":"Holographic","int":10,"bloom":35},
            "Midnight Tokyo":     {"c1":"#FF00AA","c2":"#6600FF","mode":"Electric",   "int":13,"bloom":38},
            "Radioactive":        {"c1":"#00FF00","c2":"#88FF00","mode":"Pulse",      "int":14,"bloom":44},
            "Sunset Blvd":        {"c1":"#FF0066","c2":"#FF6600","mode":"Holographic","int":10,"bloom":40},
            "Gold Drip":          {"c1":"#FFD700","c2":"#FFA500","mode":"Classic",    "int":12,"bloom":45},
            "Cotton Candy":       {"c1":"#FF69B4","c2":"#FFBFFF","mode":"Pulse",      "int":9, "bloom":36},
            "Laser Pink":         {"c1":"#FF1493","c2":"#FF66B2","mode":"Glitch",     "int":15,"bloom":34},
            "Chrome Future":      {"c1":"#FFFFFF","c2":"#AAAAAA","mode":"Holographic","int":8, "bloom":50},
            "─ Classic ─":        {"c1":"#00FFFF","c2":"#00FFFF","mode":"Classic",    "int":10,"bloom":30},
            "─ Holographic ─":    {"c1":"#00FFFF","c2":"#FF00AA","mode":"Holographic","int":10,"bloom":32},
            "─ Electric ─":       {"c1":"#00FFFF","c2":"#FF00AA","mode":"Electric",   "int":12,"bloom":35},
            "─ Pulse ─":          {"c1":"#00FFFF","c2":"#0088FF","mode":"Pulse",      "int":11,"bloom":34},
            "─ Glitch ─":         {"c1":"#FF0044","c2":"#00FFFF","mode":"Glitch",     "int":14,"bloom":33},
        }

        self.create_ui()
        self.show_welcome()
        self.animate_loop()

    def create_ui(self):
        # Header VYXR
        header = ctk.CTkFrame(self.window, fg_color=BLACK, height=140)
        header.pack(fill="x", pady=(0,20))
        header.pack_propagate(False)
        title = ctk.CTkLabel(header, text="VYXR", font=ctk.CTkFont(size=90, weight="bold", family="Orbitron"))
        title.pack(side="left", padx=70)
        subtitle = ctk.CTkLabel(header, text="cyber neon engine", font=ctk.CTkFont(size=24, slant="italic"), text_color="#666680")
        subtitle.pack(side="left", padx=20, pady=20)

        def pulse_title():
            title.configure(text_color=[VYXR_CYAN, VYXR_MAG, VYXR_PURP, "#FF0066"][int(self.frame_count/6)%4])
            self.window.after(150, pulse_title)
        pulse_title()

        main = ctk.CTkFrame(self.window, fg_color=BLACK)
        main.pack(fill="both", expand=True, padx=50)

        # Panel gauche
        left = ctk.CTkScrollableFrame(main, width=480, fg_color=VYXR_DARK, corner_radius=30)
        left.pack(side="left", fill="y", padx=(0,50))

        ctk.CTkLabel(left, text="VYXR ENGINE", font=ctk.CTkFont(size=40, weight="bold"), text_color=VYXR_MAG).pack(pady=(60,40))

        ctk.CTkButton(left, text="OPEN IMAGE", command=self.load_image,
                      fg_color=VYXR_MAG, hover_color="#FF33BB", height=70, 
                      font=ctk.CTkFont(size=28, weight="bold"), corner_radius=20).pack(pady=20, padx=40, fill="x")

        ctk.CTkLabel(left, text="SELECT STYLE", font=ctk.CTkFont(size=28, weight="bold"), text_color=VYXR_CYAN).pack(pady=(40,15))
        self.style_combo = ctk.CTkComboBox(left, values=list(self.all_styles.keys()), command=self.load_style,
                                           height=85, font=ctk.CTkFont(size=24, weight="bold"),
                                           dropdown_font=ctk.CTkFont(size=20), corner_radius=25,
                                           border_width=4, button_color="#111122", button_hover_color="#222233")
        self.style_combo.set("Synthwave King")
        self.style_combo.pack(pady=15, padx=50, fill="x")

        # Custom colors
        picker_frame = ctk.CTkFrame(left, fg_color="#111122", corner_radius=25)
        picker_frame.pack(pady=30, padx=40, fill="x")
        ctk.CTkLabel(picker_frame, text="CUSTOM COLORS", font=ctk.CTkFont(size=26, weight="bold"), text_color=VYXR_PURP).pack(pady=(20,10))
        self.color_btn1 = ctk.CTkButton(picker_frame, text="PRIMARY  ►  #00FFFF", height=70, fg_color="#00FFFF", text_color="#000",
                                        font=ctk.CTkFont(size=22, weight="bold"), corner_radius=20, command=lambda: self.open_color_picker(1))
        self.color_btn1.pack(pady=12, padx=30, fill="x")
        self.color_btn2 = ctk.CTkButton(picker_frame, text="SECONDARY  ►  #FF00AA", height=70, fg_color="#FF00AA", text_color="#000",
                                        font=ctk.CTkFont(size=22, weight="bold"), corner_radius=20, command=lambda: self.open_color_picker(2))
        self.color_btn2.pack(pady=12, padx=30, fill="x")

        # Sliders
        ctk.CTkLabel(left, text="INTENSITY", text_color=VYXR_CYAN, font=ctk.CTkFont(size=18)).pack(pady=(30,5))
        self.intensity = ctk.CTkSlider(left, from_=1, to=20, height=30); self.intensity.set(12); self.intensity.pack(pady=5, padx=60, fill="x")
        ctk.CTkLabel(left, text="BLOOM", text_color=VYXR_CYAN, font=ctk.CTkFont(size=18)).pack(pady=(20,5))
        self.bloom = ctk.CTkSlider(left, from_=5, to=80, height=30); self.bloom.set(38); self.bloom.pack(pady=5, padx=60, fill="x")

        # Exports
        ctk.CTkButton(left, text="EXPORT PNG", command=self.export_png, fg_color=VYXR_CYAN, height=80, 
                      font=ctk.CTkFont(size=30, weight="bold"), corner_radius=25).pack(pady=30, padx=40, fill="x")
        ctk.CTkButton(left, text="EXPORT GIF", command=self.export_gif, fg_color=VYXR_MAG, height=80, 
                      font=ctk.CTkFont(size=30, weight="bold"), corner_radius=25).pack(pady=15, padx=40, fill="x")
        ctk.CTkButton(left, text="EXPORT MP4 4K", command=self.export_mp4, fg_color=ACCENT, height=80, 
                      font=ctk.CTkFont(size=30, weight="bold"), corner_radius=25).pack(pady=15, padx=40, fill="x")

        # Preview
        right = ctk.CTkFrame(main, fg_color=VYXR_DARK, corner_radius=30)
        right.pack(side="right", fill="both", expand=True)
        self.preview = ctk.CTkLabel(right, text=""); self.preview.pack(expand=True, padx=40, pady=40)

    def show_welcome(self):
        bg = np.zeros((720, 1200, 3), np.uint8)
        bg[:] = (10, 5, 15)
        cv2.putText(bg, "VYXR", (180, 360), cv2.FONT_HERSHEY_DUPLEX, 10, (0,255,255), 25)
        cv2.putText(bg, "cyber neon engine", (320, 460), cv2.FONT_HERSHEY_DUPLEX, 2.8, (255,0,170), 7)
        self.display_image(bg)

    # ────── TOUTES LES AUTRES MÉTHODES IDENTIQUES ──────
    # (load_style, open_color_picker, ultimate_glow_frame, apply, exports, etc.)
    # → Je les garde exactement comme avant, juste quelques petites améliorations de messages

    def load_style(self, name):
        style = self.all_styles[name]
        self.current_c1 = style["c1"]
        self.current_c2 = style["c2"]
        self.intensity.set(style["int"])
        self.bloom.set(style["bloom"])
        self.color_btn1.configure(text=f"PRIMARY  ►  {style['c1']}", fg_color=style["c1"])
        self.color_btn2.configure(text=f"SECONDARY  ►  {style['c2']}", fg_color=style["c2"])
        self.apply()

    def open_color_picker(self, num):
        fig, ax = plt.subplots(figsize=(9, 8))
        fig.patch.set_facecolor('#0a0a1a')
        ax.set_facecolor('#0a0a1a')
        ax.axis('off')
        def apply_color(color):
            hex_col = to_hex(color).upper()
            if num == 1:
                self.current_c1 = hex_col
                self.color_btn1.configure(text=f"PRIMARY  ►  {hex_col}", fg_color=hex_col)
            else:
                self.current_c2 = hex_col
                self.color_btn2.configure(text=f"SECONDARY  ►  {hex_col}", fg_color=hex_col)
            self.apply()
            plt.close(fig)

        cyber = ["#00FFFF","#FF00AA","#39FF14","#FFD700","#FF1493","#8B00FF","#00FFAA","#FF6600","#FFFFFF","#FF3366"]
        for i, c in enumerate(cyber):
            row, col = divmod(i, 5)
            circ = plt.Circle((col+0.5, 4-row+0.5), 0.4, color=c, picker=True, edgecolor="#FFF", linewidth=4)
            ax.add_patch(circ)

        hsv_map = np.ones((80, 600, 3))
        hsv_map[..., 0] = np.linspace(0, 1, 600)
        rgb_map = hsv_to_rgb(hsv_map)
        ax.imshow(rgb_map, extent=[0.2, 5.8, 0.2, 1.5], origin="lower")

        def on_click(event):
            if event.inaxes == ax and event.xdata:
                x = int(np.clip(event.xdata*100, 0, 599))
                apply_color(rgb_map[40, x])
        fig.canvas.mpl_connect('button_press_event', on_click)
        fig.canvas.mpl_connect('pick_event', lambda e: apply_color(e.artist.get_facecolor()[0]))

        plt.suptitle("VYXR COLOR SYSTEM", fontsize=38, color=VYXR_CYAN, fontweight="bold", y=0.95)
        canvas = FigureCanvasTkAgg(fig, master=self.window)
        canvas.draw()
        canvas.get_tk_widget().place(relx=0.5, rely=0.5, anchor="center", width=780, height=680)
        ctk.CTkButton(self.window, text="×", width=60, height=60, corner_radius=30,
                      fg_color="#FF0044", font=ctk.CTkFont(size=32),
                      command=canvas.get_tk_widget().destroy).place(relx=0.94, rely=0.08)

    # (les méthodes hex_to_rgb, ultimate_glow_frame, display_image, load_image, apply, exports, animate_loop, run restent IDENTIQUES)
    # → je les copie juste pour que le fichier soit complet

    def hex_to_rgb(self, h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
    def display_image(self, cv_img):
        h, w = cv_img.shape[:2]
        scale = min(1100/w, 780/h, 1.0)
        resized = cv2.resize(cv_img, (int(w*scale), int(h*scale)))
        rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
        photo = ImageTk.PhotoImage(Image.fromarray(rgb))
        self.preview.configure(image=photo)
        self.preview.image = photo

    def load_image(self):
        path = filedialog.askopenfilename(filetypes=[("Images","*.png *.jpg *.jpeg *.webp *.bmp")])
        if path and os.path.exists(path):
            img = cv2.imread(path)
            if img is not None:
                self.original = img
                self.apply()

    def apply(self):
        if self.original is None: return
        mode = self.all_styles[self.style_combo.get()]["mode"]
        self.processed = self.ultimate_glow_frame(
            self.original.copy(), self.current_c1, self.current_c2,
            int(self.intensity.get()), int(self.bloom.get()), mode)
        self.display_image(self.processed)

    def ultimate_glow_frame(self, img, c1, c2, intensity, bloom, mode):
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(cv2.GaussianBlur(gray, (9,9), 10), 30, 100)
        edges = cv2.dilate(edges, None, iterations=2)
        result = img.astype(np.float32)
        for i in range(1, intensity + 1):
            size = i * 5 + 3
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (size, size))
            mask = cv2.dilate(edges, kernel, iterations=2)
            mask = cv2.GaussianBlur(mask, (bloom|1, bloom|1), 0)
            if mode == "Holographic":
                r = i / intensity
                col = tuple(int(a*(1-r) + b*r) for a,b in zip(self.hex_to_rgb(c1), self.hex_to_rgb(c2)))
            elif mode == "Electric":
                col = self.hex_to_rgb(c1) if i % 2 == 0 else self.hex_to_rgb(c2)
            elif mode == "Glitch":
                col = [(255,20,147),(0,255,255),(255,0,255),(255,255,0)][i%4]
            else:
                col = self.hex_to_rgb(c1)
            layer = np.full_like(img, col)
            layer = cv2.bitwise_and(layer, layer, mask=mask)
            result = cv2.addWeighted(result, 1.0, layer.astype(np.float32), 0.85, 0)
        bloom_layer = cv2.GaussianBlur(result, (bloom*4|1, bloom*4|1), 40)
        result = cv2.addWeighted(result, 0.78, bloom_layer, 0.65, 0)
        if mode == "Pulse":
            pulse = 0.6 + 0.4 * np.sin(self.frame_count * 0.25)
            result *= pulse
        if mode == "Glitch":
            h = result.shape[0]
            for _ in range(10):
                y = np.random.randint(0, h)
                shift = np.random.randint(-80, 80)
                result[y:y+8] = np.roll(result[y:y+8], shift, axis=1)
        hsv = cv2.cvtColor(result.astype(np.uint8), cv2.COLOR_BGR2HSV)
        hsv[:,:,1] = np.clip(hsv[:,:,1].astype(int) + 90, 0, 255)
        final = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
        self.frame_count += 1
        return np.clip(final, 0, 255).astype(np.uint8)

    def export_png(self):
        if not hasattr(self, 'processed'): return messagebox.showwarning("", "Apply first!")
        p = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG","*.png")])
        if p: cv2.imwrite(p, cv2.cvtColor(self.processed, cv2.COLOR_BGR2RGB))

    def export_gif(self):
        if self.original is None: return
        path = filedialog.asksaveasfilename(defaultextension=".gif", filetypes=[("GIF","*.gif")])
        if not path: return
        frames = []
        mode = self.all_styles[self.style_combo.get()]["mode"]
        for i in range(60):
            self.frame_count = i
            frame = self.ultimate_glow_frame(self.original.copy(), self.current_c1, self.current_c2,
                                             int(self.intensity.get()), int(self.bloom.get()), mode)
            frames.append(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        iio.imwrite(path, frames, fps=15, loop=0)
        messagebox.showinfo("VYXR", f"GIF ready → {os.path.basename(path)}")

    def export_mp4(self):
        if self.original is None: return
        path = filedialog.asksaveasfilename(defaultextension=".mp4", filetypes=[("MP4","*.mp4")])
        if not path: return
        writer = iio.get_writer(path, format="FFMPEG", fps=30, codec="libx264", pixelformat="yuv420p")
        mode = self.all_styles[self.style_combo.get()]["mode"]
        for i in range(90):
            self.frame_count = i
            frame = self.ultimate_glow_frame(self.original.copy(), self.current_c1, self.current_c2,
                                             int(self.intensity.get()), int(self.bloom.get()), mode)
            writer.append_data(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        writer.close()
        messagebox.showinfo("VYXR 4K", f"Video saved → {os.path.basename(path)}")

    def animate_loop(self):
        if self.original is not None:
            self.apply()
        self.window.after(60, self.animate_loop)

    def run(self):
        self.window.mainloop()

if __name__ == "__main__":
    app = VYXR()
    app.run()