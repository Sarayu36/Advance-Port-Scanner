import tkinter as tk


def open_about():

    window = tk.Toplevel()

    window.title("About PortEngine")

    window.geometry("750x700")

    window.configure(bg="#0F172A")

    # ================= TITLE =================

    tk.Label(
        window,
        text="🛡 PORTENGINE",
        bg="#0F172A",
        fg="#00E5FF",
        font=("Segoe UI", 24, "bold")
    ).pack(pady=(20, 5))

    tk.Label(
        window,
        text="AI Powered Network Scanner",
        bg="#0F172A",
        fg="white",
        font=("Segoe UI", 12)
    ).pack()

    # ================= SCROLLABLE AREA =================

    canvas = tk.Canvas(
        window,
        bg="#0F172A",
        highlightthickness=0
    )

    scrollbar = tk.Scrollbar(
        window,
        orient="vertical",
        command=canvas.yview
    )

    scroll_frame = tk.Frame(
        canvas,
        bg="#0F172A"
    )

    scroll_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(
            scrollregion=canvas.bbox("all")
        )
    )

    canvas.create_window(
        (0, 0),
        window=scroll_frame,
        anchor="nw"
    )

    canvas.configure(
        yscrollcommand=scrollbar.set
    )

    canvas.pack(
        side="left",
        fill="both",
        expand=True,
        padx=(20, 0),
        pady=15
    )

    scrollbar.pack(
        side="right",
        fill="y",
        pady=15,
        padx=(0, 20)
    )

    # ================= INFORMATION CARD =================

    card = tk.Frame(
        scroll_frame,
        bg="#1E293B",
        highlightbackground="#334155",
        highlightthickness=1
    )

    card.pack(
        fill="both",
        expand=True,
        padx=10,
        pady=10
    )

    tk.Label(
        card,
        text="Project Information",
        bg="#1E293B",
        fg="#00E5FF",
        font=("Segoe UI", 15, "bold")
    ).pack(anchor="w", padx=20, pady=(20, 10))

    info = [

        ("Project", "PortEngine"),

        ("Version", "1.0"),

        ("Developer", "K. Sarayu"),

        ("Department", "Computer Science & Engineering - AIML"),

        ("College", "Vardhaman College of Engineering"),

        ("Programming Language", "Python"),

        ("GUI Framework", "Tkinter"),

        ("Purpose", "AI Powered Network Security Scanner")

    ]

    for title, value in info:

        row = tk.Frame(
            card,
            bg="#1E293B"
        )

        row.pack(
            fill="x",
            padx=20,
            pady=6
        )

        tk.Label(
            row,
            text=title,
            width=22,
            anchor="w",
            bg="#1E293B",
            fg="#94A3B8",
            font=("Segoe UI", 11)
        ).pack(side="left")

        tk.Label(
            row,
            text=value,
            anchor="w",
            bg="#1E293B",
            fg="white",
            font=("Segoe UI", 11, "bold")
        ).pack(side="left")

    # ================= FEATURES =================

    tk.Label(
        card,
        text="\nMain Features",
        bg="#1E293B",
        fg="#00E5FF",
        font=("Segoe UI", 15, "bold")
    ).pack(anchor="w", padx=20)

    features = [
        "TCP Port Scanning",
        "UDP Port Scanning",
        "Banner Grabbing",
        "Service Detection",
        "Vulnerability Detection",
        "Network Intelligence",
        "WHOIS Lookup",
        "RDAP Lookup",
        "GeoIP Lookup",
        "Reverse DNS Lookup",
        "Activity Logging",
        "PDF Report Generation",
        "Statistics Dashboard",
        "AI Security Agent (Natural Language)",
        "Ollama Integration"
    ]

    for feature in features:

        tk.Label(
            card,
            text="• " + feature,
            bg="#1E293B",
            fg="white",
            anchor="w",
            justify="left",
            font=("Segoe UI", 10)
        ).pack(anchor="w", padx=30, pady=2)

    # ================= FOOTER =================

    tk.Label(
        card,
        text="\nDeveloped for Educational & Research Purposes",
        bg="#1E293B",
        fg="#94A3B8",
        font=("Segoe UI", 10)
    ).pack(pady=(20, 5))

    tk.Label(
        card,
        text="PortEngine © 2026",
        bg="#1E293B",
        fg="#00E5FF",
        font=("Segoe UI", 10, "bold")
    ).pack()

    tk.Button(
        card,
        text="Close",
        bg="#EF4444",
        fg="white",
        font=("Segoe UI", 11, "bold"),
        width=18,
        command=window.destroy
    ).pack(pady=20)

    # ================= MOUSE WHEEL SCROLL =================

    def _on_mousewheel(event):
        canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    canvas.bind_all("<MouseWheel>", _on_mousewheel)