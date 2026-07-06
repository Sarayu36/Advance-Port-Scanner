import tkinter as tk
from tkinter import ttk, messagebox
import socket
import requests
import whois
from ipwhois import IPWhois


# ================= COLORS =================

BG = "#0F172A"
CARD = "#1E293B"

TITLE = "#00E5FF"

TEXT = "white"

SUBTEXT = "#94A3B8"

BORDER = "#334155"


# ================= CARD =================

def create_card(parent, title):

    frame = tk.Frame(

        parent,

        bg=CARD,

        highlightbackground=BORDER,

        highlightthickness=1,

        bd=0

    )

    tk.Label(

        frame,

        text=title,

        bg=CARD,

        fg=TITLE,

        font=("Segoe UI",13,"bold")

    ).pack(
        anchor="w",
        padx=15,
        pady=(12,8)
    )

    body = tk.Frame(
        frame,
        bg=CARD
    )

    body.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=(0,12)
    )

    return frame, body


# ================= INFO ROW =================

def add_info(parent, title, value):

    row = tk.Frame(
        parent,
        bg=CARD
    )

    row.pack(
        fill="x",
        pady=4
    )

    tk.Label(

        row,

        text=title,

        width=18,

        anchor="w",

        bg=CARD,

        fg=SUBTEXT,

        font=("Segoe UI",10)

    ).pack(
        side="left"
    )

    tk.Label(

        row,

        text=str(value),

        anchor="w",

        bg=CARD,

        fg=TEXT,

        font=("Segoe UI",10,"bold")

    ).pack(
        side="left"
    )


# ================= MAIN WINDOW =================

def show_intelligence(target):

    if target.strip() == "":

        messagebox.showerror(

            "Error",

            "Please enter a target."

        )

        return

    try:

        ip = socket.gethostbyname(target)

    except:

        messagebox.showerror(

            "Error",

            "Unable to resolve target."

        )

        return


    window = tk.Toplevel()

    window.title("PortEngine Network Intelligence")

    window.geometry("1100x760")

    window.configure(bg=BG)


    tk.Label(

        window,

        text="🛡 PORTENGINE NETWORK INTELLIGENCE",

        bg=BG,

        fg=TITLE,

        font=("Segoe UI",22,"bold")

    ).pack(
        pady=20
    )


    canvas = tk.Canvas(

        window,

        bg=BG,

        highlightthickness=0

    )

    scrollbar = ttk.Scrollbar(

        window,

        orient="vertical",

        command=canvas.yview

    )

    main = tk.Frame(

        canvas,

        bg=BG

    )

    main.bind(

        "<Configure>",

        lambda e: canvas.configure(

            scrollregion=canvas.bbox("all")

        )

    )

    canvas.create_window(

        (0,0),

        window=main,

        anchor="nw"

    )

    canvas.configure(

        yscrollcommand=scrollbar.set

    )

    canvas.pack(

        side="left",

        fill="both",

        expand=True

    )

    scrollbar.pack(

        side="right",

        fill="y"

    )
        # ==========================================================
    # FIRST ROW
    # ==========================================================

    first_row = tk.Frame(
        main,
        bg=BG
    )

    first_row.pack(
        fill="x",
        padx=15,
        pady=10
    )

    # ---------------- TARGET CARD ----------------

    target_card, target_body = create_card(
        first_row,
        "🎯 TARGET INFORMATION"
    )

    target_card.pack(
        side="left",
        expand=True,
        fill="both",
        padx=8
    )

    add_info(
        target_body,
        "Target",
        target
    )

    add_info(
        target_body,
        "IP Address",
        ip
    )

    try:

        reverse_dns = socket.gethostbyaddr(ip)[0]

    except:

        reverse_dns = "Not Available"

    add_info(
        target_body,
        "Reverse DNS",
        reverse_dns
    )


    # ---------------- NETWORK CARD ----------------

    network_card, network_body = create_card(
        first_row,
        "🌐 NETWORK INFORMATION"
    )

    network_card.pack(
        side="left",
        expand=True,
        fill="both",
        padx=8
    )

    

        # ==========================================================
    # LIVE NETWORK INFORMATION
    # ==========================================================

    try:

        response = requests.get(

            f"http://ip-api.com/json/{ip}?fields=status,country,timezone,isp,org,as",

            timeout=5

        )

        geo = response.json()

    except:

        geo = {}

    add_info(

        network_body,

        "Organization",

        geo.get("org", "Not Available")

    )

    add_info(

        network_body,

        "ISP",

        geo.get("isp", "Not Available")

    )

    add_info(

        network_body,

        "ASN",

        geo.get("as", "Not Available")

    )

    add_info(

        network_body,

        "Country",

        geo.get("country", "Not Available")

    )

    add_info(

        network_body,

        "Time Zone",

        geo.get("timezone", "Not Available")

    )


    # ==========================================================
    # SECOND ROW
    # ==========================================================

    second_row = tk.Frame(
        main,
        bg=BG
    )

    second_row.pack(
        fill="x",
        padx=15,
        pady=10
    )


    # ---------------- WHOIS CARD ----------------

    whois_card, whois_body = create_card(
        second_row,
        "📝 WHOIS INFORMATION"
    )

    whois_card.pack(
        side="left",
        expand=True,
        fill="both",
        padx=8
    )

    try:

        domain = whois.whois(target)

        registrar = domain.registrar
        created = domain.creation_date
        expires = domain.expiration_date
        status = domain.status

        if isinstance(created, list):
            created = created[0]

        if isinstance(expires, list):
            expires = expires[0]

        if isinstance(status, list):
            status = status[0]

    except:

        registrar = "Not Available"
        created = "Not Available"
        expires = "Not Available"
        status = "Not Available"

    add_info(
        whois_body,
        "Registrar",
        registrar
    )

    add_info(
        whois_body,
        "Created",
        created
    )

    add_info(
        whois_body,
        "Expires",
        expires
    )

    add_info(
        whois_body,
        "Status",
        status
    )


    # ---------------- RDAP CARD ----------------

    rdap_card, rdap_body = create_card(
        second_row,
        "🛰 RDAP INFORMATION"
    )

    rdap_card.pack(
        side="left",
        expand=True,
        fill="both",
        padx=8
    )

    try:

        rdap = IPWhois(ip).lookup_rdap()

        add_info(
            rdap_body,
            "ASN",
            rdap.get("asn")
        )

        add_info(
            rdap_body,
            "Description",
            rdap.get("asn_description")
        )

        add_info(
            rdap_body,
            "Network",
            rdap["network"]["name"]
        )

        add_info(
            rdap_body,
            "Country",
            rdap["network"]["country"]
        )

    except:

        add_info(
            rdap_body,
            "RDAP",
            "Not Available"
        )
            # ==========================================================
    # FOOTER
    # ==========================================================

    footer = tk.Frame(
        main,
        bg=BG
    )

    footer.pack(
        fill="x",
        padx=20,
        pady=(30,20)
    )

    tk.Frame(
        footer,
        bg="#334155",
        height=2
    ).pack(
        fill="x",
        pady=(0,15)
    )

    tk.Label(
        footer,
        text="PortEngine v1.0",
        bg=BG,
        fg="#00E5FF",
        font=("Segoe UI", 13, "bold")
    ).pack()

    tk.Label(
        footer,
        text="Real-Time Network Intelligence",
        bg=BG,
        fg="white",
        font=("Segoe UI", 10)
    ).pack(pady=(2,0))

    tk.Label(
        footer,
        text="Powered by DNS • WHOIS • RDAP • GeoIP",
        bg=BG,
        fg="#94A3B8",
        font=("Segoe UI", 9)
    ).pack(pady=(2,15))

    close_btn = tk.Button(

        footer,

        text="Close",

        bg="#EF4444",

        fg="white",

        activebackground="#DC2626",

        activeforeground="white",

        font=("Segoe UI", 11, "bold"),

        width=18,

        relief="flat",

        cursor="hand2",

        command=window.destroy

    )

    close_btn.pack(
        pady=5
    )

    tk.Frame(
        footer,
        bg="#334155",
        height=2
    ).pack(
        fill="x",
        pady=(20,0)
    )