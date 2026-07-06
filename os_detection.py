import tkinter as tk
from tkinter import messagebox
import socket
import subprocess
import shutil
import platform
import threading
import re
import xml.etree.ElementTree as ET


# ================= GLOBAL COLORS =================

BG_COLOR = "#0F172A"
CARD_COLOR = "#111827"
CYAN = "#00FFFF"
GREEN = "#22C55E"
YELLOW = "#FACC15"
RED = "#EF4444"
WHITE = "#FFFFFF"
GRAY = "#94A3B8"


# ================= MAIN OS DETECTION FUNCTION =================

def detect_os(target, parent, add_log):

    target = target.strip()

    if target == "":

        messagebox.showerror(
            "OS Detection",
            "Please enter a target first."
        )

        return


    add_log(
        f"OS detection started for {target}"
    )


    # Create progress window immediately

    progress_window = tk.Toplevel(parent)

    progress_window.title(
        "PortEngine OS Detection"
    )

    progress_window.geometry(
        "500x260"
    )

    progress_window.configure(
        bg=BG_COLOR
    )

    progress_window.resizable(
        False,
        False
    )

    progress_window.transient(parent)


    title_label = tk.Label(
        progress_window,
        text="OS FINGERPRINT ANALYSIS",
        font=("Segoe UI", 17, "bold"),
        fg=CYAN,
        bg=BG_COLOR
    )

    title_label.pack(
        pady=(30, 10)
    )


    target_label = tk.Label(
        progress_window,
        text=f"Target: {target}",
        font=("Segoe UI", 11),
        fg=WHITE,
        bg=BG_COLOR
    )

    target_label.pack(
        pady=5
    )


    status_label = tk.Label(
        progress_window,
        text="Preparing detection...",
        font=("Segoe UI", 11),
        fg=YELLOW,
        bg=BG_COLOR
    )

    status_label.pack(
        pady=20
    )


    info_label = tk.Label(
        progress_window,
        text=(
            "Nmap fingerprinting and network evidence\n"
            "may take some time."
        ),
        font=("Segoe UI", 9),
        fg=GRAY,
        bg=BG_COLOR,
        justify="center"
    )

    info_label.pack()


    # Start detection without freezing dashboard

    detection_thread = threading.Thread(
        target=run_os_detection,
        args=(
            target,
            parent,
            add_log,
            progress_window,
            status_label
        ),
        daemon=True
    )

    detection_thread.start()


# ================= SAFE STATUS UPDATE =================

def update_status(
    parent,
    progress_window,
    status_label,
    text
):

    def apply_update():

        try:

            if progress_window.winfo_exists():

                status_label.config(
                    text=text
                )

        except tk.TclError:

            pass


    parent.after(
        0,
        apply_update
    )


# ================= DETECTION ENGINE =================

def run_os_detection(
    target,
    parent,
    add_log,
    progress_window,
    status_label
):

    try:

        update_status(
            parent,
            progress_window,
            status_label,
            "Validating target..."
        )


        # Local targets are detected directly

        if target.lower() in [
            "localhost",
            "127.0.0.1",
            "::1"
        ]:

            detect_local_system(
                target,
                parent,
                add_log,
                progress_window
            )

            return


        # Resolve any valid domain or IP

        update_status(
            parent,
            progress_window,
            status_label,
            "Resolving target to IP address..."
        )


        try:

            ip_address = socket.gethostbyname(
                target
            )

        except socket.gaierror:

            finish_with_error(
                parent,
                progress_window,
                add_log,
                (
                    "The target could not be resolved.\n\n"
                    "Enter a valid IP address or domain name."
                )
            )

            return


        update_status(
            parent,
            progress_window,
            status_label,
            f"Resolved IP: {ip_address}"
        )


        # Check whether Nmap exists

        nmap_path = shutil.which(
            "nmap"
        )


        if nmap_path is None:

            finish_with_error(
                parent,
                progress_window,
                add_log,
                (
                    "Nmap was not found.\n\n"
                    "Make sure Nmap is installed and available "
                    "in the system PATH."
                )
            )

            return


        update_status(
            parent,
            progress_window,
            status_label,
            "Running Nmap OS fingerprinting..."
        )


        run_nmap_detection(
            target,
            ip_address,
            nmap_path,
            parent,
            add_log,
            progress_window,
            status_label
        )


    except Exception as error:

        finish_with_error(
            parent,
            progress_window,
            add_log,
            f"OS detection failed.\n\n{error}"
        )
        
# ================= LOCAL SYSTEM DETECTION =================

def detect_local_system(
    target,
    parent,
    add_log,
    progress_window
):

    try:

        os_name = platform.system()
        os_release = platform.release()
        os_version = platform.version()
        architecture = platform.machine()

        result = (
            "PORTENGINE OS DETECTION\n\n"
            f"Target: {target}\n\n"
            f"Detected OS: {os_name} {os_release}\n"
            f"Version: {os_version}\n"
            f"Architecture: {architecture}\n\n"
            "Confidence: Very High\n"
            "Method: Direct Local System Information\n\n"
            "The target is this computer, so the operating "
            "system information was read directly from the "
            "local system instead of estimated through "
            "network fingerprinting."
        )

        finish_detection(
            parent,
            progress_window,
            add_log,
            result
        )

    except Exception as error:

        finish_with_error(
            parent,
            progress_window,
            add_log,
            f"Local OS detection failed.\n\n{error}"
        )


# ================= NMAP DETECTION =================

def run_nmap_detection(
    target,
    ip_address,
    nmap_path,
    parent,
    add_log,
    progress_window,
    status_label
):

    try:

        command = [
            nmap_path,
            "-O",
            "-sV",
            "--osscan-guess",
            "-oX",
            "-",
            ip_address
        ]

        process = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=180,
            creationflags=(
                subprocess.CREATE_NO_WINDOW
                if platform.system() == "Windows"
                else 0
            )
        )

        xml_output = process.stdout.strip()

        if xml_output == "":

            error_message = process.stderr.strip()

            finish_with_error(
                parent,
                progress_window,
                add_log,
                (
                    "Nmap did not return a usable result.\n\n"
                    f"Target: {target}\n"
                    f"Resolved IP: {ip_address}\n\n"
                    f"Details: "
                    f"{error_message or 'No output returned.'}\n\n"
                    "On Windows, active OS fingerprinting may "
                    "require running VS Code as Administrator."
                )
            )

            return

        update_status(
            parent,
            progress_window,
            status_label,
            "Analyzing Nmap fingerprint results..."
        )

        analyze_nmap_result(
            target,
            ip_address,
            xml_output,
            parent,
            add_log,
            progress_window,
            status_label
        )

    except subprocess.TimeoutExpired:

        finish_with_error(
            parent,
            progress_window,
            add_log,
            (
                "OS detection timed out.\n\n"
                "The target may be heavily filtered, offline, "
                "or protected by a firewall."
            )
        )

    except Exception as error:

        finish_with_error(
            parent,
            progress_window,
            add_log,
            f"Nmap detection failed.\n\n{error}"
        )


# ================= ANALYZE NMAP RESULT =================

def analyze_nmap_result(
    target,
    ip_address,
    xml_output,
    parent,
    add_log,
    progress_window,
    status_label
):

    try:

        root = ET.fromstring(
            xml_output
        )

        host = root.find("host")

        if host is None:

            finish_with_error(
                parent,
                progress_window,
                add_log,
                (
                    "No active host result was returned.\n\n"
                    f"Target: {target}\n"
                    f"Resolved IP: {ip_address}\n\n"
                    "The target may be offline, filtered, "
                    "or not responding to fingerprint probes."
                )
            )

            return


        # ================= HOST STATUS =================

        status_element = host.find("status")

        host_status = "unknown"

        if status_element is not None:

            host_status = status_element.get(
                "state",
                "unknown"
            )


        # ================= OS FINGERPRINTS =================

        os_matches = []

        os_element = host.find("os")

        if os_element is not None:

            for match in os_element.findall(
                "osmatch"
            ):

                name = match.get(
                    "name",
                    "Unknown"
                )

                try:

                    accuracy = int(
                        match.get(
                            "accuracy",
                            "0"
                        )
                    )

                except ValueError:

                    accuracy = 0

                os_matches.append(
                    (name, accuracy)
                )


        os_matches.sort(
            key=lambda item: item[1],
            reverse=True
        )


        # ================= SERVICE EVIDENCE =================

        service_evidence = []

        service_os_hints = []

        ports_element = host.find(
            "ports"
        )

        if ports_element is not None:

            for port_element in ports_element.findall(
                "port"
            ):

                state_element = port_element.find(
                    "state"
                )

                if state_element is None:

                    continue

                if state_element.get(
                    "state"
                ) != "open":

                    continue


                port_number = port_element.get(
                    "portid",
                    "?"
                )

                protocol = port_element.get(
                    "protocol",
                    "?"
                )

                service_element = port_element.find(
                    "service"
                )

                if service_element is None:

                    continue


                service_name = service_element.get(
                    "name",
                    "unknown"
                )

                product = service_element.get(
                    "product",
                    ""
                )

                version = service_element.get(
                    "version",
                    ""
                )

                os_type = service_element.get(
                    "ostype",
                    ""
                )


                evidence = (
                    f"Port {port_number}/{protocol}: "
                    f"{service_name}"
                )

                if product:

                    evidence += (
                        f" | {product}"
                    )

                if version:

                    evidence += (
                        f" {version}"
                    )

                if os_type:

                    evidence += (
                        f" | OS hint: {os_type}"
                    )

                    service_os_hints.append(
                        os_type
                    )


                service_evidence.append(
                    evidence
                )


        update_status(
            parent,
            progress_window,
            status_label,
            "Collecting TTL supporting evidence..."
        )


        collect_ttl_evidence(
            target,
            ip_address,
            host_status,
            os_matches,
            service_evidence,
            service_os_hints,
            parent,
            add_log,
            progress_window
        )


    except ET.ParseError:

        finish_with_error(
            parent,
            progress_window,
            add_log,
            "Nmap returned an unreadable XML result."
        )

    except Exception as error:

        finish_with_error(
            parent,
            progress_window,
            add_log,
            f"Result analysis failed.\n\n{error}"
        )
# ================= TTL EVIDENCE =================

def collect_ttl_evidence(
    target,
    ip_address,
    host_status,
    os_matches,
    service_evidence,
    service_os_hints,
    parent,
    add_log,
    progress_window
):

    ttl_value = None
    ttl_hint = "No TTL evidence available"

    try:

        if platform.system() == "Windows":

            ping_command = [
                "ping",
                "-n",
                "1",
                "-w",
                "2500",
                ip_address
            ]

        else:

            ping_command = [
                "ping",
                "-c",
                "1",
                "-W",
                "2",
                ip_address
            ]


        ping_result = subprocess.run(
            ping_command,
            capture_output=True,
            text=True,
            timeout=5,
            creationflags=(
                subprocess.CREATE_NO_WINDOW
                if platform.system() == "Windows"
                else 0
            )
        )


        ttl_match = re.search(
            r"ttl[=\s](\d+)",
            ping_result.stdout,
            re.IGNORECASE
        )


        if ttl_match:

            ttl_value = int(
                ttl_match.group(1)
            )


            if ttl_value <= 64:

                ttl_hint = (
                    "Commonly consistent with Unix/Linux-based systems"
                )


            elif ttl_value <= 128:

                ttl_hint = (
                    "Commonly consistent with Windows-based systems"
                )


            else:

                ttl_hint = (
                    "Commonly consistent with some network devices"
                )


    except Exception:

        pass


    build_final_result(
        target,
        ip_address,
        host_status,
        os_matches,
        service_evidence,
        service_os_hints,
        ttl_value,
        ttl_hint,
        parent,
        add_log,
        progress_window
    )


# ================= CONFIDENCE + FINAL RESULT =================

def build_final_result(
    target,
    ip_address,
    host_status,
    os_matches,
    service_evidence,
    service_os_hints,
    ttl_value,
    ttl_hint,
    parent,
    add_log,
    progress_window
):

    # Default result when evidence is insufficient

    detected_os = "Could not be reliably determined"
    confidence = "Insufficient evidence"
    nmap_accuracy = 0
    result_status = "UNKNOWN"


    # Nmap fingerprint is the strongest evidence

    if os_matches:

        detected_os = os_matches[0][0]
        nmap_accuracy = os_matches[0][1]

        if nmap_accuracy >= 95:

            confidence = "High"
            result_status = "DETECTED"

        elif nmap_accuracy >= 85:

            confidence = "Medium"
            result_status = "LIKELY"

        else:

            confidence = "Low"
            result_status = "POSSIBLE"


    # Service hints are only supporting evidence

    elif service_os_hints:

        unique_hints = list(
            dict.fromkeys(
                service_os_hints
            )
        )

        detected_os = ", ".join(
            unique_hints[:3]
        )

        confidence = "Low"
        result_status = "POSSIBLE"


    # TTL alone must never claim an exact OS

    elif ttl_value is not None:

        detected_os = "OS family could not be confirmed"
        confidence = "Very Low"
        result_status = "WEAK HEURISTIC ONLY"


    result = (
        "PORTENGINE OS FINGERPRINT ANALYSIS\n\n"

        f"Target: {target}\n"
        f"Resolved IP: {ip_address}\n"
        f"Host Status: {host_status}\n\n"

        f"Result Status: {result_status}\n"
        f"Best OS Match: {detected_os}\n"
        f"Confidence: {confidence}\n"
    )


    if os_matches:

        result += (
            f"Nmap Fingerprint Accuracy: "
            f"{nmap_accuracy}%\n"
        )


    result += (
        "\nDETECTION METHODS\n"
        "• Nmap active OS fingerprinting\n"
        "• Service and version detection\n"
        "• TTL supporting evidence\n"
        "• Combined confidence assessment\n\n"
    )


    # ================= NMAP MATCHES =================

    result += "TOP OS FINGERPRINT MATCHES\n"

    if os_matches:

        for name, accuracy in os_matches[:5]:

            result += (
                f"• {name} — {accuracy}% match\n"
            )

    else:

        result += (
            "• No reliable Nmap OS fingerprint was returned.\n"
        )


    # ================= SERVICE EVIDENCE =================

    result += "\nSERVICE / VERSION EVIDENCE\n"

    if service_evidence:

        for evidence in service_evidence[:8]:

            result += (
                f"• {evidence}\n"
            )

    else:

        result += (
            "• No useful open-service fingerprint was available.\n"
        )


    # ================= TTL EVIDENCE =================

    result += "\nTTL SUPPORTING EVIDENCE\n"

    if ttl_value is not None:

        result += (
            f"• Observed TTL: {ttl_value}\n"
            f"• Interpretation: {ttl_hint}\n"
        )

    else:

        result += (
            "• The target did not return usable TTL evidence.\n"
        )


    # ================= EXPLANATION =================

    result += (
        "\nASSESSMENT NOTE\n"
        "Remote operating-system detection is based on network "
        "fingerprints and available evidence. A domain may resolve "
        "to a load balancer, CDN, firewall, proxy, or shared server "
        "instead of the actual backend system.\n\n"

        "Nmap fingerprint accuracy is shown when available. "
        "Service information and TTL are supporting evidence only. "
        "PortEngine does not present a weak TTL guess as a confirmed "
        "operating system."
    )


    finish_detection(
        parent,
        progress_window,
        add_log,
        result
    )


# ================= FINISH SUCCESSFULLY =================

def finish_detection(
    parent,
    progress_window,
    add_log,
    result
):

    def finish():

        try:

            if progress_window.winfo_exists():

                progress_window.destroy()

        except tk.TclError:

            pass


        try:

            add_log(
                "OS detection completed"
            )

        except Exception:

            pass


        show_result_window(
            parent,
            result
        )


    parent.after(
        0,
        finish
    )


# ================= FINISH WITH ERROR =================

def finish_with_error(
    parent,
    progress_window,
    add_log,
    error_message
):

    def finish():

        try:

            if progress_window.winfo_exists():

                progress_window.destroy()

        except tk.TclError:

            pass


        try:

            add_log(
                "OS detection failed"
            )

        except Exception:

            pass


        messagebox.showerror(
            "OS Detection",
            error_message
        )


    parent.after(
        0,
        finish
    )


# ================= RESULT WINDOW =================

def show_result_window(
    parent,
    result
):

    result_window = tk.Toplevel(
        parent
    )

    result_window.title(
        "PortEngine OS Detection"
    )

    result_window.geometry(
        "760x650"
    )

    result_window.minsize(
        650,
        500
    )

    result_window.configure(
        bg=BG_COLOR
    )


    title_label = tk.Label(
        result_window,
        text="OS FINGERPRINT ANALYSIS",
        font=("Segoe UI", 18, "bold"),
        fg=CYAN,
        bg=BG_COLOR
    )

    title_label.pack(
        pady=(18, 8)
    )


    result_frame = tk.Frame(
        result_window,
        bg=CARD_COLOR
    )

    result_frame.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=10
    )


    scrollbar = tk.Scrollbar(
        result_frame
    )

    scrollbar.pack(
        side="right",
        fill="y"
    )


    result_text = tk.Text(
        result_frame,
        bg=CARD_COLOR,
        fg=WHITE,
        insertbackground=WHITE,
        font=("Consolas", 10),
        wrap="word",
        padx=18,
        pady=18,
        bd=0,
        yscrollcommand=scrollbar.set
    )

    result_text.pack(
        side="left",
        fill="both",
        expand=True
    )


    scrollbar.config(
        command=result_text.yview
    )


    result_text.insert(
        "1.0",
        result
    )


    result_text.config(
        state="disabled"
    )


    close_button = tk.Button(
        result_window,
        text="Close",
        command=result_window.destroy,
        bg=RED,
        fg=WHITE,
        font=("Segoe UI", 10, "bold"),
        bd=0,
        padx=28,
        pady=8
    )

    close_button.pack(
        pady=(5, 15)
    )