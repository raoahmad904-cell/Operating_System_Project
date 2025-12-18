# ============================================================
# File: main.py
# Responsible Member: Hasaan Ashraf
# Task: "Classy" UI Visualization & System Integration
# ============================================================

import tkinter as tk
from tkinter import ttk, font
import threading
from warehouse_ops import WarehouseController

# --- Configuration & Theme Constants ---
BUFFER_SIZE = 8
NUM_PRODUCERS = 3
NUM_CONSUMERS = 2

# Modern Dark Theme Palette
C_BG_MAIN = "#2c3e50"      # Dark Blue-Grey Background
C_BG_PANEL = "#34495e"     # Lighter Panel Background
C_TEXT_LIGHT = "#ecf0f1"   # Almost White Text
C_ACCENT = "#3498db"       # Bright Blue Accent
C_WARNING = "#e74c3c"      # Red for Pause/Danger
C_SUCCESS = "#2ecc71"      # Green for Go
C_POINTER_IN = "#00ffff"   # Cyan for IN pointer
C_POINTER_OUT = "#ff00ff"  # Magenta for OUT pointer

class ModernWarehouseUI:
    def __init__(self, root):
        self.root = root
        self.root.title("OS Project: High-Speed Warehouse Sync")
        self.root.geometry("900x650")
        self.root.config(bg=C_BG_MAIN)
        
        # Initialize Backend Integration
        self.controller = WarehouseController(BUFFER_SIZE)

        self._setup_styles()
        self._build_gui_layout()
        self._start_backend_threads()
        self._animate_ui()

    def _setup_styles(self):
        """Configures ttk styles for a modern look over standard tk."""
        self.style = ttk.Style()
        self.style.theme_use('clam') # 'clam' theme supports custom coloring better

        # Configure Frame, Label, Button styles to match dark theme
        self.style.configure("TFrame", background=C_BG_MAIN)
        self.style.configure("Panel.TFrame", background=C_BG_PANEL, relief="ridge", borderwidth=2)
        
        self.style.configure("TLabel", background=C_BG_MAIN, foreground=C_TEXT_LIGHT, font=("Helvetica", 10))
        self.style.configure("Header.TLabel", font=("Helvetica", 22, "bold"), foreground=C_ACCENT)
        self.style.configure("SubHeader.TLabel", font=("Helvetica", 12), foreground="#bdc3c7")
        self.style.configure("Status.TLabel", background=C_BG_PANEL, font=("Consolas", 11), foreground=C_ACCENT)

        # Customizing Buttons
        self.style.configure("TButton", font=("Helvetica", 10, "bold"), borderwidth=0, padding=6)
        self.style.map("TButton", background=[('active', C_ACCENT), ('!active', C_BG_PANEL)], foreground=[('!active', C_TEXT_LIGHT)])
        
        # Red Pause Button Style
        self.style.configure("Pause.TButton", background=C_WARNING, foreground=C_TEXT_LIGHT)
        self.style.map("Pause.TButton", background=[('active', "#c0392b"), ('!active', C_WARNING)])

        # Customizing Sliders (Scale)
        self.style.configure("Horizontal.TScale", background=C_BG_PANEL, troughcolor=C_BG_MAIN, sliderthickness=15)

    def _build_gui_layout(self):
        # 1. Header Section
        header_frame = ttk.Frame(self.root, padding="20 20 20 10")
        header_frame.pack(fill=tk.X)
        ttk.Label(header_frame, text="WAREHOUSE SYNCHRONIZATION SYSTEM", style="Header.TLabel").pack()
        ttk.Label(header_frame, text="OS Project | Manual Pointer & Lock Implementation", style="SubHeader.TLabel").pack()

        # 2. Visualization Canvas Section (The main display)
        canvas_frame = ttk.Frame(self.root, padding=20)
        canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        # Dark canvas with a subtle border
        self.canvas = tk.Canvas(canvas_frame, bg="#22313f", highlightthickness=0, height=250)
        self.canvas.pack(fill=tk.BOTH, expand=True, pady=10)

        # 3. Status Bar Section
        status_panel = ttk.Frame(self.root, style="Panel.TFrame", padding=10)
        status_panel.pack(fill=tk.X, padx=20, pady=(0, 10))
        self.status_var = tk.StringVar(value="System Initializing...")
        ttk.Label(status_panel, textvariable=self.status_var, style="Status.TLabel").pack(anchor=tk.W)

        # 4. Control Panel Section
        controls_panel = ttk.Frame(self.root, style="Panel.TFrame", padding="20 15")
        controls_panel.pack(fill=tk.X, padx=20, pady=(0, 20))

        # Slider Controls Grid
        controls_grid = ttk.Frame(controls_panel, style="Panel.TFrame")
        controls_grid.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Producer Speed Control
        ttk.Label(controls_grid, text="⚙️ Producer Delay (sec)", style="TLabel", background=C_BG_PANEL).grid(row=0, column=0, padx=10, sticky="w")
        self.prod_scale = ttk.Scale(controls_grid, from_=0.1, to=3.0, value=1.5, command=self._update_speeds)
        self.prod_scale.grid(row=1, column=0, padx=10, sticky="ew")

        # Consumer Speed Control
        ttk.Label(controls_grid, text="📦 Consumer Delay (sec)", style="TLabel", background=C_BG_PANEL).grid(row=0, column=1, padx=10, sticky="w")
        self.cons_scale = ttk.Scale(controls_grid, from_=0.1, to=3.0, value=2.0, command=self._update_speeds)
        self.cons_scale.grid(row=1, column=1, padx=10, sticky="ew")
        
        controls_grid.columnconfigure(0, weight=1)
        controls_grid.columnconfigure(1, weight=1)

        # Action Buttons
        button_frame = ttk.Frame(controls_panel, style="Panel.TFrame")
        button_frame.pack(side=tk.RIGHT, padx=(20, 0))
        
        self.btn_pause = ttk.Button(button_frame, text="⏸ PAUSE SYSTEM", style="Pause.TButton", command=self._toggle_pause_ui)
        self.btn_pause.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="EXIT APPLICATION", command=self.root.quit).pack(side=tk.LEFT, padx=5)

    def _start_backend_threads(self):
        # Start Producer Threads
        for i in range(NUM_PRODUCERS):
            t = threading.Thread(target=self.controller.run_producer_thread, args=(i + 1,))
            t.daemon = True # Ensures threads die when main window closes
            t.start()

        # Start Consumer Threads
        for i in range(NUM_CONSUMERS):
            t = threading.Thread(target=self.controller.run_consumer_thread, args=(i + 1,))
            t.daemon = True
            t.start()

    def _update_speeds(self, _val):
        # Real-time update of backend delays from UI sliders
        self.controller.producer_delay = float(self.prod_scale.get())
        self.controller.consumer_delay = float(self.cons_scale.get())

    def _toggle_pause_ui(self):
        is_paused = self.controller.toggle_pause_state()
        if is_paused:
            self.btn_pause.config(text="▶ RESUME SYSTEM", style="TButton") # Change style back to normal green/blue
        else:
            self.btn_pause.config(text="⏸ PAUSE SYSTEM", style="Pause.TButton") # Change style to red warning

    def _animate_ui(self):
        """The main GUI loop that polls the backend state."""
        # 1. Fetch State from Backend
        snap = self.controller.memory.get_snapshot()
        
        # 2. Update Visuals
        self._draw_buffer_visualization(snap)
        self.status_var.set(f"STATUS: {self.controller.latest_activity} | Buffer Load: {snap['fill_level']}/{snap['capacity']}")

        # 3. Schedule next update in 80ms (approx 12fps for smooth look)
        self.root.after(80, self._animate_ui)

    def _draw_buffer_visualization(self, snap):
        self.canvas.delete("all")
        
        # Canvas Dimensions
        c_width = self.canvas.winfo_width()
        c_height = self.canvas.winfo_height()
        
        # Geometry Calculations for centering
        num_slots = snap['capacity']
        slot_w = 90
        slot_h = 110
        padding_x = 15
        total_w = num_slots * (slot_w + padding_x)
        start_x = (c_width - total_w) / 2
        start_y = (c_height - slot_h) / 2 - 20

        # Draw background container track
        self.canvas.create_rectangle(start_x - 10, start_y - 10, start_x + total_w, start_y + slot_h + 10,
                                     fill=C_BG_MAIN, outline=C_BG_PANEL, width=3)

        for i in range(num_slots):
            x = start_x + i * (slot_w + padding_x)
            y = start_y
            item = snap['buffer_data'][i]

            # --- Draw Slot Container ---
            if item:
                # Slot is FULL: Use item's producer color
                bg_col = item.color
                outline_col = C_TEXT_LIGHT
                # Draw glowing effect
                self.canvas.create_rectangle(x-2, y-2, x+slot_w+2, y+slot_h+2, outline=bg_col, width=2)
                self.canvas.create_rectangle(x, y, x + slot_w, y + slot_h, fill=bg_col, outline=outline_col, width=2)
                
                # Draw Item Details (Icon + ID)
                self.canvas.create_text(x + slot_w/2, y + 35, text="📦", font=("Arial", 28))
                self.canvas.create_text(x + slot_w/2, y + 75, text=item.display_id, font=("Consolas", 10, "bold"), fill=C_BG_MAIN)
            else:
                # Slot is EMPTY: Faint outline look
                self.canvas.create_rectangle(x, y, x + slot_w, y + slot_h, fill=C_BG_MAIN, outline="#546e7a", width=2, dash=(5,3))
                self.canvas.create_text(x + slot_w/2, y + slot_h/2, text="Empty", font=("Helvetica", 10), fill="#546e7a")

            # --- Draw Index Label ---
            self.canvas.create_text(x + slot_w/2, y + slot_h + 25, text=f"Slot [{i}]", fill="#bdc3c7", font=("Consolas", 9))

            # --- Draw Pointers (Neon Arrows) ---
            # IN Pointer (Write Head) - Top Cyan Arrow
            if i == snap['in_ptr']:
                self.canvas.create_text(x + slot_w/2, y - 35, text="⬇ IN", fill=C_POINTER_IN, font=("Arial Black", 14))
                self.canvas.create_line(x, y-5, x+slot_w, y-5, fill=C_POINTER_IN, width=3) # Highlight line over slot

            # OUT Pointer (Read Head) - Bottom Magenta Arrow
            if i == snap['out_ptr']:
                self.canvas.create_text(x + slot_w/2, y + slot_h + 55, text="⬆ OUT", fill=C_POINTER_OUT, font=("Arial Black", 14))
                self.canvas.create_line(x, y+slot_h+5, x+slot_w, y+slot_h+5, fill=C_POINTER_OUT, width=3) # Highlight line under slot

if __name__ == "__main__":
    # Set up root window properties before initiating app
    root = tk.Tk()
    # Optional: Try to set a real icon if available (skipping for portability)
    # root.iconbitmap('icon.ico') 
    app = ModernWarehouseUI(root)
    root.mainloop()