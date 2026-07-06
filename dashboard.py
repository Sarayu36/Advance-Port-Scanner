from os_detection import detect_os
import subprocess
import shutil
import xml.etree.ElementTree as ET
from ai_assistant import open_ai_agent
from intelligence import show_intelligence
from geoip import get_location
from reports import generate_report
from reports import export_logs
from reports import show_statistics
import tkinter as tk
print("LATEST FILE RUNNING")
from tkinter import ttk, messagebox
import socket
import requests
import threading
import re
import platform
from datetime import datetime

dashboard = tk.Tk()
dashboard.title("PortEngine Dashboard")
dashboard.geometry("1200x700")
dashboard.configure(bg="#0F111A")

open_ports_count = 0
closed_ports_count = 0

# Simple Vulnerability Database
risk_services = {

    "ftp": (
        "High Risk",
        "Anonymous login may be enabled"
    ),

    "telnet": (
        "High Risk",
        "Credentials transmitted in plaintext"
    ),

    "smtp": (
        "Medium Risk",
        "Mail relay misconfiguration possible"
    ),

    "ssh": (
        "Low Risk",
        "Ensure strong passwords and disable root login"
    ),

    "http": (
        "Medium Risk",
        "Traffic is not encrypted. Prefer HTTPS"
    ),

    "https": (
        "Low Risk",
        "Keep SSL/TLS configuration updated"
    )
}

# ================= BANNER GRABBING =================

def grab_banner(target, port):
    
    try:

        sock = socket.socket(
            socket.AF_INET,
            socket.SOCK_STREAM
        )

        sock.settimeout(3)
        sock.connect((target, port))

        try:
            sock.send(b"HEAD / HTTP/1.0\r\n\r\n")
        except:
            pass

        banner = sock.recv(1024).decode(
            errors="ignore"
        ).strip()

        sock.close()

        if banner == "":
            return "No Banner"

        return banner[:60]

    except:
        return "Unknown"

    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2)
        sock.connect((target, port))

        banner = sock.recv(1024).decode(
            errors="ignore").strip()

        sock.close()

        if banner == "":
            return "No Banner"

        return banner[:40]

    except:
        return "Unknown"


# ================= PORT SCANNING =================

def scan_port(target, port):

    global open_ports_count, closed_ports_count

    try:

        sock = socket.socket(
            socket.AF_INET,
            socket.SOCK_STREAM
        )

        sock.settimeout(0.5)

        result = sock.connect_ex((target, port))

        try:
            service = socket.getservbyport(port)
        except:
            service = "Unknown"

        if result == 0:
            add_log(f"Port {port} OPEN")

            open_ports_count += 1

            banner = grab_banner(target, port)

            risk, vulnerability = risk_services.get(
    service.lower(),
    ("Unknown", "No known issues")
)

            tree.insert(
                "",
                "end",
                values=(
    port,
    service,
    "TCP",
    "Open",
    banner,
    f"{risk}: {vulnerability}"
)
            )

            open_ports_label.config(
                text=str(open_ports_count)
            )

        else:
            add_log(f"Port {port} CLOSED")

            closed_ports_count += 1

            tree.insert(
                "",
                "end",
                values=(
                    port,
                    service,
                    "TCP",
                    "Closed",
                    "-",
                    "-"
                )
            )

            closed_ports_label.config(
                text=str(closed_ports_count)
            )

        sock.close()

    except:
        pass


# ================= START SCAN =================

def start_scan():

    global open_ports_count, closed_ports_count

    target = target_entry.get()
    start_port = start_entry.get()
    end_port = end_entry.get()

    if target == "" or start_port == "" or end_port == "":
        messagebox.showerror(
            "Error",
            "Please fill all fields"
        )
        return

    try:
        start_port = int(start_port)
        end_port = int(end_port)

    except:
        messagebox.showerror(
            "Error",
            "Ports must be numeric"
        )
        return

    for item in tree.get_children():
        tree.delete(item)

    open_ports_count = 0
    closed_ports_count = 0

    open_ports_label.config(text="0")
    closed_ports_label.config(text="0")
    progress["value"] = 0

    total_ports = end_port - start_port + 1

    for index, port in enumerate(range(start_port, end_port + 1)):
        if scan_type.get()=="TCP":
            scan_function = scan_port
        else:
            scan_function = scan_udp_port

        progress["value"] = ((index + 1) / total_ports) * 100

        dashboard.update_idletasks()

        thread = threading.Thread(
            target=scan_function,
            args=(target, port)
        )
        thread.daemon = True
        thread.start()


# ================= SIDEBAR =================
# ================= REPORTS WINDOW =================

def open_reports():

    report_window = tk.Toplevel()

    report_window.title("Reports")

    report_window.geometry("450x350")

    report_window.configure(bg="#111827")

    tk.Label(
        report_window,
        text="Reports Center",
        font=("Arial", 18, "bold"),
        fg="#00FFFF",
        bg="#111827"
    ).pack(pady=20)

    tk.Button(
        report_window,
        text="Generate PDF Report",
        width=25,
        bg="#00FFFF",
        fg="black",
        command=lambda: generate_report(
    tree,
    target_entry.get(),
    open_ports_count,
    closed_ports_count
)
    ).pack(pady=10)

    tk.Button(
        report_window,
        text="Export Logs",
        width=25,
        bg="#9C27B0",
        fg="white",
        command=lambda: export_logs(log_text)
    ).pack(pady=10)

    tk.Button(
        report_window,
        text="Show Statistics",
        width=25,
        bg="#2196F3",
        fg="white",
        command=lambda: show_statistics(
    open_ports_count,
    closed_ports_count
)
    ).pack(pady=10)

    tk.Button(
        report_window,
        text="Close",
        width=25,
        bg="#F44336",
        fg="white",
        command=report_window.destroy
    ).pack(pady=20)

#===UDP SCAN FUNCTION===
def scan_udp_port(target, port):
    
    global open_ports_count, closed_ports_count

    try:

        sock = socket.socket(
            socket.AF_INET,
            socket.SOCK_DGRAM
        )

        sock.settimeout(2)

        sock.sendto(
            b"Hello",
            (target, port)
        )

        try:
            data, addr = sock.recvfrom(1024)

            status = "Open"
            add_log(f"UDP Port {port} OPEN")

            open_ports_count += 1

        except socket.timeout:

            status = "Open|Filtered"
            add_log(f"UDP Port {port} OPEN/FILTERED")

            open_ports_count += 1

        tree.insert(
            "",
            "end",
            values=(
                port,
                "Unknown",
                "UDP",
                status,
                "-",
                "-"
            )
        )

        open_ports_label.config(
            text=str(open_ports_count)
        )

        sock.close()

    except:

        closed_ports_count += 1
        add_log(f"UDP Port {port} CLOSED")


# ================= AI ANALYSIS =================

def analyze_vulnerabilities():

    analysis = ""

    for row in tree.get_children():

        values = tree.item(row)["values"]

        port = values[0]
        service = str(values[1]).lower()
        status = values[3]

        if status != "Open":
            continue

        if service == "ftp":
            analysis += (
                f"Port {port} (FTP) is OPEN.\n"
                "Risk: High\n"
                "Recommendation:\n"
                "- Disable anonymous login.\n"
                "- Prefer SFTP.\n\n"
            )

        elif service == "telnet":
            analysis += (
                f"Port {port} (Telnet) is OPEN.\n"
                "Risk: High\n"
                "Recommendation:\n"
                "- Replace Telnet with SSH.\n\n"
            )

        elif service == "ssh":
            analysis += (
                f"Port {port} (SSH) is OPEN.\n"
                "Risk: Low\n"
                "Recommendation:\n"
                "- Use strong passwords.\n"
                "- Disable root login.\n\n"
            )

        elif service == "http":
            analysis += (
                f"Port {port} (HTTP) is OPEN.\n"
                "Risk: Medium\n"
                "Recommendation:\n"
                "- Use HTTPS whenever possible.\n\n"
            )

    if analysis == "":
        analysis = "No major vulnerabilities detected."

    messagebox.showinfo(
        "AI Vulnerability Analysis",
        analysis
    )
# ================= LOGGING =================

def add_log(message):

    current_time = datetime.now().strftime("%H:%M:%S")

    log_text.insert(
        tk.END,
        f"[{current_time}] {message}\n"
    )

    log_text.see(tk.END)

# ================= AI PROMPT =================

def process_prompt():

    prompt = prompt_entry.get().lower()

    pattern = r"scan\s+(.+?)\s+from\s+port\s+(\d+)\s+to\s+(\d+)"

    match = re.search(pattern, prompt)

    if match:

        target = match.group(1)
        start_port = match.group(2)
        end_port = match.group(3)

        target_entry.delete(0, tk.END)
        target_entry.insert(0, target)

        start_entry.delete(0, tk.END)
        start_entry.insert(0, start_port)

        end_entry.delete(0, tk.END)
        end_entry.insert(0, end_port)

        messagebox.showinfo(
            "AI Assistant",
            "Fields filled successfully!"
        )

    else:

        messagebox.showerror(
            "Error",
            "Example:\nScan localhost from port 1 to 100"
        )

sidebar = tk.Frame(
    dashboard,
    bg="#111827",
    width=250
)

sidebar.pack(side="left", fill="y")

logo = tk.Label(
    sidebar,
    text="PortEngine",
    font=("Arial", 22, "bold"),
    fg="#00FFFF",
    bg="#111827"
)

logo.pack(pady=30)

menu_items = [
    "🏠 Dashboard",
    "🛰 Intelligence",
    "🤖 AI Assistant",
    "📄 Reports",
    "🚪 Logout"

]
    
for item in menu_items:
    
    if item == "🛰 Intelligence":
        command = lambda: show_intelligence(
            target_entry.get()
        )

    elif item == "🤖 AI Assistant":
        command = open_ai_agent

    elif item == "📄 Reports":
        command = open_reports

    elif item == "🚪 Logout":
        command = dashboard.destroy

    else:
        command = None

    btn = tk.Button(
        sidebar,
        text=item,
        font=("Arial", 14),
        fg="white",
        bg="#111827",
        activebackground="#1F2937",
        activeforeground="#00FFFF",
        bd=0,
        anchor="w",
        padx=20,
        command=command
    )

    btn.pack(
        fill="x",
        pady=10
    )

# ================= MAIN FRAME =================

# ================= SCROLLABLE MAIN AREA =================

container = tk.Frame(dashboard)
container.pack(fill="both", expand=True)

canvas = tk.Canvas(
    container,
    bg="#0F111A",
    highlightthickness=0
)

scrollbar = tk.Scrollbar(
    container,
    orient="vertical",
    command=canvas.yview
)

main_frame = tk.Frame(
    canvas,
    bg="#0F111A"
)

main_frame.bind(
    "<Configure>",
    lambda e: canvas.configure(
        scrollregion=canvas.bbox("all")
    )
)

canvas.create_window(
    (0, 0),
    window=main_frame,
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

title = tk.Label(
    main_frame,
    text="Dashboard Overview",
    font=("Arial", 24, "bold"),
    fg="white",
    bg="#0F111A"
)

title.pack(pady=20)

# ================= CARDS =================

cards_frame = tk.Frame(
    main_frame,
    bg="#0F111A"
)

cards_frame.pack(pady=20)

# Open Ports Card

card1 = tk.Frame(
    cards_frame,
    bg="#1F2937",
    width=180,
    height=120
)

card1.pack(side="left", padx=20)
card1.pack_propagate(False)

tk.Label(
    card1,
    text="Open Ports",
    font=("Arial", 14, "bold"),
    fg="#00FFFF",
    bg="#1F2937"
).pack(pady=15)

open_ports_label = tk.Label(
    card1,
    text="0",
    font=("Arial", 28, "bold"),
    fg="white",
    bg="#1F2937"
)

open_ports_label.pack()

# Closed Ports Card

card2 = tk.Frame(
    cards_frame,
    bg="#1F2937",
    width=180,
    height=120
)

card2.pack(side="left", padx=20)
card2.pack_propagate(False)

tk.Label(
    card2,
    text="Closed Ports",
    font=("Arial", 14, "bold"),
    fg="#00FFFF",
    bg="#1F2937"
).pack(pady=15)

closed_ports_label = tk.Label(
    card2,
    text="0",
    font=("Arial", 28, "bold"),
    fg="white",
    bg="#1F2937"
)

closed_ports_label.pack()

# Vulnerability Card

card3 = tk.Frame(
    cards_frame,
    bg="#1F2937",
    width=180,
    height=120
)

card3.pack(side="left", padx=20)
card3.pack_propagate(False)

tk.Label(
    card3,
    text="Vulnerabilities",
    font=("Arial", 14, "bold"),
    fg="#00FFFF",
    bg="#1F2937"
).pack(pady=15)

tk.Label(
    card3,
    text="Enabled",
    font=("Arial", 20, "bold"),
    fg="white",
    bg="#1F2937"
).pack()

# ================= SCAN FRAME =================

scan_frame = tk.Frame(
    main_frame,
    bg="#1F2937",
    width=700,
    height=750
)

scan_frame.pack(pady=20)
scan_frame.pack_propagate(False)

tk.Label(
    scan_frame,
    text="Scan Configuration",
    font=("Arial", 18, "bold"),
    fg="#00FFFF",
    bg="#1F2937"
).pack(pady=10)

tk.Label(
    scan_frame,
    text="Target IP / Domain",
    fg="white",
    bg="#1F2937"
).pack()

target_entry = tk.Entry(
    scan_frame,
    width=40
)

target_entry.pack(pady=10)

port_frame = tk.Frame(
    scan_frame,
    bg="#1F2937"
)

port_frame.pack()

tk.Label(
    port_frame,
    text="Start Port",
    fg="white",
    bg="#1F2937"
).grid(row=0, column=0)

start_entry = tk.Entry(
    port_frame,
    width=10
)

start_entry.grid(row=0, column=1, padx=10)

tk.Label(
    port_frame,
    text="End Port",
    fg="white",
    bg="#1F2937"
).grid(row=0, column=2)

end_entry = tk.Entry(
    port_frame,
    width=10
)

end_entry.grid(row=0, column=3, padx=10)
scan_type = tk.StringVar(value="TCP")

tcp_radio = tk.Radiobutton(
    scan_frame,
    text="TCP Scan",
    variable=scan_type,
    value="TCP",
    bg="#1F2937",
    fg="white",
    selectcolor="#1F2937"
)

tcp_radio.pack()

udp_radio = tk.Radiobutton(
    scan_frame,
    text="UDP Scan",
    variable=scan_type,
    value="UDP",
    bg="#1F2937",
    fg="white",
    selectcolor="#1F2937"
)

udp_radio.pack()


scan_btn = tk.Button(
    scan_frame,
    text="Start Scan",
    bg="#C6FF00",
    fg="black",
    font=("Arial", 12, "bold"),
    width=20,
    command=start_scan
)

scan_btn.pack(pady=20)

os_btn = tk.Button(
    scan_frame,
    text="Detect OS",
    bg="#FF9800",
    fg="black",
    font=("Arial", 11, "bold"),
    command=lambda: detect_os(
        target_entry.get(),
        dashboard,
        add_log
    )
)

os_btn.pack(pady=5)

geo_btn = tk.Button(
    scan_frame,
    text="Get Location",
    bg="#4CAF50",
    fg="white",
    font=("Arial", 11, "bold"),
    command=lambda: get_location(target_entry.get())
)

geo_btn.pack(pady=5)

export_btn = tk.Button(
    scan_frame,
    text="Export Logs",
    bg="#9C27B0",
    fg="white",
    font=("Arial", 11, "bold"),
    command=export_logs
)



# ================= PROGRESS BAR =================

progress = ttk.Progressbar(
    scan_frame,
    orient="horizontal",
    length=400,
    mode="determinate"
)

progress.pack(pady=10)
# ================= AI SECTION =================


ai_frame = tk.Frame(
    scan_frame,
    bg="#1F2937"
)

ai_frame.pack(pady=10)

tk.Label(
    ai_frame,
    text="AI Prompt",
    font=("Arial", 12, "bold"),
    fg="#00FFFF",
    bg="#1F2937"
).pack()

prompt_entry = tk.Entry(
    ai_frame,
    width=50,
    font=("Arial", 11)
)

prompt_entry.pack(pady=5)

ai_btn = tk.Button(
    ai_frame,
    text="Process Prompt",
    bg="#00FFFF",
    fg="black",
    font=("Arial", 11, "bold"),
    command=process_prompt
)

ai_btn.pack(pady=5)
# ================= PROGRESS BAR =================

progress = ttk.Progressbar(
    scan_frame,
    orient="horizontal",
    length=400,
    mode="determinate"
)

progress.pack(pady=10)

# ================= RESULTS TABLE =================
# ================= LOG PANEL =================

log_title = tk.Label(
    main_frame,
    text="Activity Logs",
    font=("Arial", 16, "bold"),
    fg="white",
    bg="#0F111A"
)

log_title.pack(pady=10)

# ================= LOG PANEL =================

log_frame = tk.Frame(main_frame)
log_frame.pack(pady=10, fill="both", expand=True)

log_scroll = tk.Scrollbar(log_frame)
log_scroll.pack(side="right", fill="y")

log_text = tk.Text(
    log_frame,
    height=8,
    width=90,
    bg="#111827",
    fg="#00FF00",
    font=("Consolas", 10),
    yscrollcommand=log_scroll.set
)

log_text.pack(side="left", fill="both", expand=True)

log_scroll.config(command=log_text.yview)

table_title = tk.Label(
    main_frame,
    text="Scan Results",
    font=("Arial", 18, "bold"),
    fg="white",
    bg="#0F111A"
)

table_title.pack()

columns = (
    "Port",
    "Service",
    "Protocol",
    "Status",
    "Banner",
    "Vulnerability"
)


# ================= TABLE FRAME =================

table_frame = tk.Frame(main_frame)
table_frame.pack(
    padx=20,
    pady=10,
    fill="both",
    expand=True
)

# Scrollbars
vertical_scroll = ttk.Scrollbar(
    table_frame,
    orient="vertical"
)

horizontal_scroll = ttk.Scrollbar(
    table_frame,
    orient="horizontal"
)

# Scan results table
tree = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings",
    height=8,
    yscrollcommand=vertical_scroll.set,
    xscrollcommand=horizontal_scroll.set
)

# Headings
for col in columns:
    tree.heading(col, text=col)

# Smaller column sizes
tree.column("Port", width=60, minwidth=60, anchor="center")
tree.column("Service", width=100, minwidth=100, anchor="center")
tree.column("Protocol", width=80, minwidth=80, anchor="center")
tree.column("Status", width=80, minwidth=80, anchor="center")
tree.column("Banner", width=180, minwidth=180, anchor="w")
tree.column("Vulnerability", width=300, minwidth=300, anchor="w")

# Connect scrollbars
vertical_scroll.config(command=tree.yview)
horizontal_scroll.config(command=tree.xview)

# Correct layout
tree.grid(
    row=0,
    column=0,
    sticky="nsew"
)

vertical_scroll.grid(
    row=0,
    column=1,
    sticky="ns"
)

horizontal_scroll.grid(
    row=1,
    column=0,
    sticky="ew"
)

# Allow table to resize properly
table_frame.grid_rowconfigure(
    0,
    weight=1
)

table_frame.grid_columnconfigure(
    0,
    weight=1
)
def _on_mousewheel(event):
    canvas.yview_scroll(
        int(-1 * (event.delta / 120)),
        "units"
    )

canvas.bind_all(
    "<MouseWheel>",
    _on_mousewheel
)

dashboard.mainloop()