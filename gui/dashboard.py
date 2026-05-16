import customtkinter as ctk
from PIL import Image, ImageTk
import cv2

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class Dashboard(ctk.CTk):
    def __init__(self, start_callback, stop_callback, update_thresholds_callback):
        super().__init__()

        self.title("Driver Drowsiness Detection System")
        self.geometry("1000x700")
        
        self.start_callback = start_callback
        self.stop_callback = stop_callback
        self.update_thresholds_callback = update_thresholds_callback

        # Layout
        self.grid_columnconfigure(0, weight=3) # Video panel
        self.grid_columnconfigure(1, weight=1) # Control panel
        self.grid_rowconfigure(0, weight=1)

        # Video Frame
        self.video_frame = ctk.CTkFrame(self)
        self.video_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        self.video_label = ctk.CTkLabel(self.video_frame, text="")
        self.video_label.pack(expand=True, fill="both", padx=5, pady=5)

        # Control Panel
        self.control_frame = ctk.CTkFrame(self)
        self.control_frame.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")

        # Status Badge
        self.status_label = ctk.CTkLabel(self.control_frame, text="STATUS: INACTIVE", font=("Helvetica", 24, "bold"), text_color="gray")
        self.status_label.pack(pady=20)

        # Stats
        self.stats_frame = ctk.CTkFrame(self.control_frame)
        self.stats_frame.pack(fill="x", padx=10, pady=10)
        
        self.ear_label = ctk.CTkLabel(self.stats_frame, text="EAR: 0.00", font=("Helvetica", 16))
        self.ear_label.pack(pady=5)
        
        self.mar_label = ctk.CTkLabel(self.stats_frame, text="MAR: 0.00", font=("Helvetica", 16))
        self.mar_label.pack(pady=5)
        
        self.fatigue_label = ctk.CTkLabel(self.stats_frame, text="Fatigue Score: 0", font=("Helvetica", 16))
        self.fatigue_label.pack(pady=5)

        # Controls
        self.btn_frame = ctk.CTkFrame(self.control_frame)
        self.btn_frame.pack(fill="x", padx=10, pady=20)
        
        self.start_btn = ctk.CTkButton(self.btn_frame, text="Start Camera", command=self.start_camera, fg_color="green")
        self.start_btn.pack(pady=10, fill="x")
        
        self.stop_btn = ctk.CTkButton(self.btn_frame, text="Stop Camera", command=self.stop_camera, fg_color="red", state="disabled")
        self.stop_btn.pack(pady=10, fill="x")

        # Threshold Sliders
        self.slider_frame = ctk.CTkFrame(self.control_frame)
        self.slider_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(self.slider_frame, text="EAR Sensitivity (Eye)").pack()
        self.ear_slider = ctk.CTkSlider(self.slider_frame, from_=0.15, to=0.35, command=self.slider_event)
        self.ear_slider.set(0.25)
        self.ear_slider.pack(pady=5)
        
        ctk.CTkLabel(self.slider_frame, text="MAR Sensitivity (Yawn)").pack()
        self.mar_slider = ctk.CTkSlider(self.slider_frame, from_=0.4, to=0.8, command=self.slider_event)
        self.mar_slider.set(0.6)
        self.mar_slider.pack(pady=5)

    def slider_event(self, value):
        ear = self.ear_slider.get()
        mar = self.mar_slider.get()
        self.update_thresholds_callback(ear, mar)

    def start_camera(self):
        self.start_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.status_label.configure(text="STATUS: ACTIVE", text_color="green")
        self.start_callback()

    def stop_camera(self):
        self.stop_btn.configure(state="disabled")
        self.start_btn.configure(state="normal")
        self.status_label.configure(text="STATUS: INACTIVE", text_color="gray")
        self.video_label.configure(image="")
        self.stop_callback()

    def update_frame(self, frame):
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image = Image.fromarray(frame_rgb)
        
        # Determine current window size to scale video appropriately
        w = self.video_frame.winfo_width()
        h = self.video_frame.winfo_height()
        if w > 10 and h > 10:
            image = image.resize((w-20, h-20))
        else:
            image = image.resize((640, 480))
        
        photo = ImageTk.PhotoImage(image=image)
        self.video_label.configure(image=photo)
        self.video_label.image = photo

    def update_stats(self, ear, mar, fatigue, status):
        self.ear_label.configure(text=f"EAR: {ear:.2f}")
        self.mar_label.configure(text=f"MAR: {mar:.2f}")
        self.fatigue_label.configure(text=f"Fatigue Score: {fatigue:.1f}")
        
        if status == "SLEEPY" or status == "DISTRACTED":
            self.status_label.configure(text=f"STATUS: {status}", text_color="orange")
        elif status == "ALERT":
            self.status_label.configure(text="STATUS: CRITICAL ALERT!", text_color="red")
        else:
            self.status_label.configure(text="STATUS: ACTIVE", text_color="green")
