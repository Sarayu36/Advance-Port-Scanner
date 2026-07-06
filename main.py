import tkinter as tk
from PIL import Image, ImageTk
from about import open_about

# ================= NAVIGATION =================


def open_dashboard():
    root.destroy()
    import dashboard


# ================= OPEN DASHBOARD =================

def open_dashboard():
    root.destroy()
    import dashboard


# ================= MAIN WINDOW =================

root = tk.Tk()
root.title("PortEngine")
root.geometry("1200x700")
root.configure(bg="#000000")
root.resizable(False, False)


# ================= BACKGROUND =================

bg_image = Image.open("assets/bg.jpg")
bg_image = bg_image.resize((1200, 700))

bg_photo = ImageTk.PhotoImage(bg_image)

bg_label = tk.Label(
    root,
    image=bg_photo
)

bg_label.place(
    x=0,
    y=0,
    relwidth=1,
    relheight=1
)


# ================= NAVBAR =================

navbar = tk.Frame(
    root,
    bg="#0A0A0A"
)

navbar.place(
    x=80,
    y=30,
    width=1040,
    height=60
)



# ================= LOGO =================

logo = tk.Label(
    navbar,
    text="PortEngine",
    font=("Arial", 20, "bold"),
    fg="#C6FF00",
    bg="#0A0A0A"
)

logo.pack(
    side="left",
    padx=30
)




# ================= MENU =================


about = tk.Button(
    navbar,
    text="About",
    command=open_about,
    bg="#0A0A0A",
    fg="white",
    bd=0,
    activebackground="#0A0A0A",
    activeforeground="#C6FF00",
    cursor="hand2"
)
about.pack(side="left", padx=20)


# ================= LANDING PAGE =================

# ================= LANDING PAGE =================

heading = tk.Label(
    root,
    text="Ensuring Your\nNetwork's Safety",
    font=("Arial", 38, "bold"),
    fg="white",
    bg="#000000",
    justify="left"
)

heading.place(
    x=80,
    y=220
)


description = tk.Label(
    root,
    text=(
        "Advanced Port Scanner provides intelligent\n"
        "network security analysis and vulnerability detection."
    ),
    font=("Arial", 14),
    fg="lightgray",
    bg="#000000",
    justify="left"
)

description.place(
    x=85,
    y=380
)


# ================= GET STARTED =================

get_started = tk.Button(
    root,
    text="Get Started",
    command=open_dashboard,
    bg="#C6FF00",
    fg="black",
    activebackground="#AEEA00",
    activeforeground="black",
    font=("Arial", 14, "bold"),
    bd=0,
    padx=25,
    pady=10,
    cursor="hand2"
)

get_started.place(
    x=90,
    y=500
)


# ================= FOOTER =================

footer = tk.Label(
    root,
    text="PortEngine v1.0  •  AI-Powered Network Security Scanner",
    font=("Arial", 9),
    fg="#9CA3AF",
    bg="#000000"
)

footer.place(
    x=80,
    y=650
)


# ================= START APPLICATION =================

root.mainloop()