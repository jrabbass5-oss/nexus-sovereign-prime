
import tkinter as tk

# ============================================================================
# SOVEREIGN UI CONSTANTS
# ============================================================================
COLOR_BG_DARK = "#0f0f12"
COLOR_BG_PANEL = "#16161a"
COLOR_ACCENT_CYAN = "#00f3ff"
COLOR_ACCENT_GREEN = "#00ff9f"
COLOR_ACCENT_PURPLE = "#7f5af0"
COLOR_TEXT_MAIN = "#fffffe"
COLOR_TEXT_MUTED = "#94a1b2"
FONT_MAIN = ("Segoe UI", 10)
FONT_HEADER = ("Segoe UI", 12, "bold")

class SovereignButton(tk.Button):
    """
    A button that feels alive. 
    - Dark default state.
    - Neon text and lighter background on hover.
    - 'Hand' cursor to invite interaction.
    """
    def __init__(self, master, text, command, accent_color=COLOR_ACCENT_CYAN, **kwargs):
        self.default_bg = kwargs.get('bg', '#2a2a30')
        self.hover_bg = kwargs.pop('hover_bg', '#333333')
        self.accent = accent_color
        
        super().__init__(master, text=text, command=command,
                         bg=self.default_bg,
                         fg=COLOR_TEXT_MAIN,
                         font=("Segoe UI", 10, "bold"),
                         relief=tk.FLAT,
                         activebackground=self.hover_bg,
                         activeforeground=self.accent,
                         cursor="hand2",
                         padx=15, pady=8,
                         **kwargs)
        
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)

    def on_enter(self, e):
        self.config(bg=self.hover_bg, fg=self.accent)

    def on_leave(self, e):
        self.config(bg=self.default_bg, fg=COLOR_TEXT_MAIN)

class NeonLabel(tk.Label):
    """
    Text that stands out.
    """
    def __init__(self, master, text, color=COLOR_ACCENT_CYAN, size=12, **kwargs):
        bg_color = kwargs.pop("bg", COLOR_BG_DARK)
        fg_color = kwargs.pop("fg", color)
        
        super().__init__(master, text=text, 
                         bg=bg_color, 
                         fg=fg_color,
                         font=("Segoe UI", size, "bold"),
                         **kwargs)

class StatusPill(tk.Label):
    """
    A pulsing status indicator.
    """
    def __init__(self, master, status_text="ONLINE", **kwargs):
        super().__init__(master, text=f"• {status_text}",
                         bg=kwargs.get("bg", COLOR_BG_PANEL),
                         fg=COLOR_ACCENT_GREEN,
                         font=("Consolas", 9),
                         **kwargs)
        self.is_pulsing = True
        self.pulse_state = 0
        self.pulse()

    def pulse(self):
        if not self.is_pulsing: return
        
        # Simple toggle for now, could be smooth color transition
        current_fg = self.cget("fg")
        new_fg = "#00ff9f" if current_fg == "#005533" else "#005533" # Bright <-> Dim Green
        
        self.config(fg=new_fg)
        self.after(800, self.pulse)

class HUDFrame(tk.Frame):
    """
    A container with a subtle border, looking like a panel.
    """
    def __init__(self, master, **kwargs):
        super().__init__(master, 
                         bg=COLOR_BG_PANEL, 
                         highlightbackground="#2a2a30", 
                         highlightthickness=1,
                         **kwargs)
