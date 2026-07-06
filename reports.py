from tkinter import filedialog, messagebox
from reportlab.pdfgen import canvas as pdf_canvas
from tkinter import messagebox
import tkinter as tk
from datetime import datetime
import matplotlib.pyplot as plt


# ================= PDF REPORT =================

def generate_report(
    tree,
    target,
    open_ports,
    closed_ports
):

    # Open Windows "Save As" dialog
    file_path = filedialog.asksaveasfilename(
        title="Save PortEngine Report",
        defaultextension=".pdf",
        filetypes=[
            ("PDF Files", "*.pdf")
        ],
        initialfile=f"PortEngine_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    )

    # User clicked Cancel
    if not file_path:
        return

    try:

        pdf = pdf_canvas.Canvas(file_path)

        pdf.setFont("Helvetica-Bold", 18)
        pdf.drawString(
            170,
            800,
            "PORTENGINE SCAN REPORT"
        )

        pdf.setFont("Helvetica", 12)

        pdf.drawString(
            50,
            760,
            f"Target : {target}"
        )

        pdf.drawString(
            50,
            740,
            f"Generated : {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}"
        )

        pdf.drawString(
            50,
            720,
            f"Open Ports : {open_ports}"
        )

        pdf.drawString(
            250,
            720,
            f"Closed Ports : {closed_ports}"
        )

        y = 680

        pdf.setFont(
            "Helvetica-Bold",
            10
        )

        pdf.drawString(40, y, "Port")
        pdf.drawString(90, y, "Service")
        pdf.drawString(180, y, "Protocol")
        pdf.drawString(270, y, "Status")
        pdf.drawString(350, y, "Banner")
        pdf.drawString(470, y, "Risk")

        y -= 20

        pdf.setFont(
            "Helvetica",
            9
        )

        for row in tree.get_children():

            values = tree.item(row)["values"]

            if y < 50:

                pdf.showPage()

                y = 800

                pdf.setFont(
                    "Helvetica-Bold",
                    10
                )

                pdf.drawString(40, y, "Port")
                pdf.drawString(90, y, "Service")
                pdf.drawString(180, y, "Protocol")
                pdf.drawString(270, y, "Status")
                pdf.drawString(350, y, "Banner")
                pdf.drawString(470, y, "Risk")

                y -= 20

                pdf.setFont(
                    "Helvetica",
                    9
                )

            pdf.drawString(
                40,
                y,
                str(values[0])
            )

            pdf.drawString(
                90,
                y,
                str(values[1])
            )

            pdf.drawString(
                180,
                y,
                str(values[2])
            )

            pdf.drawString(
                270,
                y,
                str(values[3])
            )

            pdf.drawString(
                350,
                y,
                str(values[4])[:18]
            )

            pdf.drawString(
                470,
                y,
                str(values[5])
            )

            y -= 20

        pdf.save()

        messagebox.showinfo(
            "Success",
            f"PDF Report saved successfully!\n\n{file_path}"
        )

    except Exception as error:

        messagebox.showerror(
            "Report Error",
            f"Could not save the PDF report.\n\n{error}"
        )

# ================= EXPORT LOGS =================

def export_logs(log_text):

    logs = log_text.get("1.0", tk.END)

    if logs.strip() == "":

        messagebox.showwarning(
            "Warning",
            "No logs available."
        )

        return

    with open("scan_logs.txt", "w") as file:

        file.write(logs)

    messagebox.showinfo(
        "Success",
        "Logs exported successfully!"
    )


# ================= PIE CHART =================

def show_statistics(open_ports,
                    closed_ports):

    if open_ports == 0 and closed_ports == 0:

        messagebox.showwarning(
            "Warning",
            "No scan results available."
        )

        return

    labels = [
        "Open Ports",
        "Closed Ports"
    ]

    values = [
        open_ports,
        closed_ports
    ]

    colors = [
        "#A8DADC",
        "#FFB4A2"
    ]

    plt.figure(figsize=(7,7))

    plt.pie(

        values,

        labels=labels,

        colors=colors,

        autopct="%1.1f%%",

        startangle=90,

        shadow=True,

        wedgeprops={
            "edgecolor":"white",
            "linewidth":2
        }

    )

    plt.title(
        "Port Scan Statistics",
        fontsize=16,
        fontweight="bold"
    )

    plt.axis("equal")

    plt.show()