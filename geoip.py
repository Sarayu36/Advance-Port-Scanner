import socket
import requests
import tkinter as tk
from tkinter import messagebox


# ================= IP GEOLOCATION =================

def get_location(target):

    if target.strip() == "":

        messagebox.showerror(
            "Error",
            "Please enter a target."
        )
        return

    try:

        # Convert domain to IP
        ip = socket.gethostbyname(target)

        response = requests.get(

            f"http://ip-api.com/json/{ip}?fields=status,message,query,country,timezone,isp,org,as",

            timeout=5

        )

        data = response.json()

        if data.get("status") != "success":

            messagebox.showerror(
                "GeoIP Error",
                data.get("message", "Unable to fetch GeoIP information.")
            )

            return

        report = f"""
══════════════════════════════════════
        🌍 IP GEOLOCATION REPORT
══════════════════════════════════════

🌐 Target       : {target}

📡 IP Address   : {data.get("query")}

🏢 Organization : {data.get("org") or "Not Available"}

📡 ISP          : {data.get("isp") or "Not Available"}

🛰 ASN          : {data.get("as") or "Not Available"}

🌍 Country      : {data.get("country") or "Not Available"}

🕒 Time Zone    : {data.get("timezone") or "Not Available"}

══════════════════════════════════════

NOTE

• Information is obtained from a live GeoIP service.

• The country represents the registered
  network location of the IP address.

• Exact physical location of a person
  cannot be determined using an IP address.

══════════════════════════════════════
"""

        window = tk.Toplevel()

        window.title("GeoIP Intelligence")

        window.geometry("700x500")

        window.configure(bg="#111827")

        text = tk.Text(

            window,

            bg="#0F172A",

            fg="#00FF99",

            font=("Consolas", 11),

            wrap="word",

            bd=0

        )

        text.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        text.insert(
            "1.0",
            report
        )

        text.config(state="disabled")

        tk.Button(

            window,

            text="Close",

            bg="#00FFFF",

            fg="black",

            font=("Arial", 11, "bold"),

            width=15,

            command=window.destroy

        ).pack(pady=10)

    except Exception as e:

        messagebox.showerror(
            "GeoIP Error",
            str(e)
        )