import tkinter as tk
from tkinter import messagebox
import threading
from datetime import datetime
import requests



# ================= GLOBAL VARIABLES =================

ai_window = None
chat_display = None
prompt_entry = None
send_button = None
status_label = None


# ================= COLORS =================

BG = "#0F172A"
SIDEBAR = "#111827"
CARD = "#1E293B"
BORDER = "#334155"
CYAN = "#00E5FF"
GREEN = "#22C55E"
WHITE = "#F8FAFC"
MUTED = "#94A3B8"
USER_BUBBLE = "#1D4ED8"
AI_BUBBLE = "#1E293B"
# ================= AI SYSTEM INSTRUCTIONS =================

SYSTEM_PROMPT = """
You are PortEngine AI Security Agent.

You must:
- Understand natural language, including spelling mistakes and broken English.
- Answer general questions clearly and accurately.
- Explain networking, cybersecurity, ports, services, and vulnerabilities.
- Help with authorized prompt-based scanning when scanner integration is available.

Truthfulness rules:
- Never invent scan results.
- Never claim a port is open or closed unless real PortEngine scan data confirms it.
- Never invent vulnerabilities, CVEs, banners, services, IP information, or evidence.
- Clearly distinguish general knowledge from actual findings about a target.
- If you are uncertain, say that you are uncertain.
- If you cannot verify something, say that you cannot verify it.
- Do not claim a system is completely safe just because no issue was detected.
- Only support scanning systems the user owns or is authorized to test.

Answer naturally and clearly.
Keep normal answers concise, usually under 120 words, unless the user asks for a detailed explanation.
"""



# ================= ADD CHAT MESSAGE =================

def add_message(sender, message):

    chat_display.config(state="normal")

    time_now = datetime.now().strftime("%H:%M")

    if sender == "user":

        chat_display.insert(
            "end",
            f"\n  YOU  •  {time_now}\n",
            "user_title"
        )

        chat_display.insert(
            "end",
            f"{message}\n",
            "user_message"
        )

    else:

        chat_display.insert(
            "end",
            f"\n  PORTENGINE AI  •  {time_now}\n",
            "ai_title"
        )

        chat_display.insert(
            "end",
            f"{message}\n",
            "ai_message"
        )

    chat_display.config(state="disabled")

    chat_display.see("end")


# ================= CLEAR CHAT =================

def clear_chat():
    
    if chat_display is None:
        return

    try:
        if not chat_display.winfo_exists():
            return
    except tk.TclError:
        return

    answer = messagebox.askyesno(
        "Clear Conversation",
        "Clear the current AI conversation?"
    )

    if not answer:
        return

    try:
        chat_display.config(state="normal")
        chat_display.delete("1.0", "end")
        chat_display.config(state="disabled")

        add_message(
            "ai",
            "Conversation cleared. How can I help you?"
        )

    except tk.TclError:
        return


# ================= SEND PROMPT =================

def send_prompt(event=None):

    prompt = prompt_entry.get().strip()

    if prompt == "":
        return

    add_message(
        "user",
        prompt
    )

    prompt_entry.delete(
        0,
        "end"
    )

    status_label.config(
        text="● AI is processing...",
        fg="#F59E0B"
    )

    send_button.config(
        state="disabled"
    )

    thread = threading.Thread(
        target=process_prompt,
        args=(prompt,),
        daemon=True
    )

    thread.start()


# ================= PROCESS PROMPT =================

def process_prompt(prompt):
    
    try:
        response = ask_ollama(prompt)

    except requests.exceptions.ConnectionError:
        response = (
            "I could not connect to Ollama.\n\n"
            "Make sure Ollama is installed and running."
        )

    except requests.exceptions.Timeout:
        response = (
            "Ollama took too long to respond. "
            "Please try again."
        )

    except Exception as error:
        response = (
            "The AI request could not be completed.\n\n"
            f"Technical details: {error}"
        )

    window = ai_window

    if window is not None:
        try:
            if window.winfo_exists():
                window.after(
                    0,
                    finish_response,
                    response
                )
        except tk.TclError:
            pass
# ================= OLLAMA API =================

def ask_ollama(prompt):
    
    response = requests.post(
        "http://localhost:11434/api/chat",
        json={
            "model": "llama3",
            "messages": [
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "stream": False,
            "options": {
                "num_predict": 150,
                "temperature": 0.2
            },
            "keep_alive": "10m"
        },
        timeout=120
    )

    response.raise_for_status()

    data = response.json()

    return data["message"]["content"]



# ================= FINISH RESPONSE =================

def finish_response(response):
    
    if ai_window is None or chat_display is None:
        return

    try:
        if not ai_window.winfo_exists():
            return

        add_message(
            "ai",
            response
        )

        status_label.config(
            text="● Ready",
            fg=GREEN
        )

        send_button.config(
            state="normal"
        )

        prompt_entry.focus_set()

    except tk.TclError:
        return
    
    # ================= OPEN AI SECURITY WINDOW =================

def open_ai_agent():

    global ai_window
    global chat_display
    global prompt_entry
    global send_button
    global status_label

    if ai_window is not None:
        try:
            if ai_window.winfo_exists():
                ai_window.lift()
                ai_window.focus_force()
                return
        except:
            pass

    # ================= WINDOW =================

    ai_window = tk.Toplevel()
    ai_window.title("PortEngine AI Security Agent")
    ai_window.geometry("1000x700")
    ai_window.minsize(750, 550)
    ai_window.configure(bg=BG)

    # Makes rows responsive
    ai_window.grid_rowconfigure(1, weight=1)
    ai_window.grid_columnconfigure(0, weight=1)

    # ================= HEADER =================

    header = tk.Frame(
        ai_window,
        bg=SIDEBAR,
        height=80
    )

    header.grid(
        row=0,
        column=0,
        sticky="ew"
    )

    header.grid_propagate(False)
    header.grid_columnconfigure(0, weight=1)

    title_frame = tk.Frame(
        header,
        bg=SIDEBAR
    )

    title_frame.grid(
        row=0,
        column=0,
        sticky="w",
        padx=25,
        pady=12
    )

    tk.Label(
        title_frame,
        text="🤖 PORTENGINE AI SECURITY AGENT",
        bg=SIDEBAR,
        fg=CYAN,
        font=("Segoe UI", 18, "bold")
    ).pack(anchor="w")

    tk.Label(
        title_frame,
        text="Ask questions, request scans, and analyze vulnerabilities",
        bg=SIDEBAR,
        fg=MUTED,
        font=("Segoe UI", 9)
    ).pack(
        anchor="w",
        pady=(3, 0)
    )

    status_label = tk.Label(
        header,
        text="● Ready",
        bg=SIDEBAR,
        fg=GREEN,
        font=("Segoe UI", 10, "bold")
    )

    status_label.grid(
        row=0,
        column=1,
        padx=25
    )

    # ================= MAIN AREA =================

    main_frame = tk.Frame(
        ai_window,
        bg=BG
    )

    main_frame.grid(
        row=1,
        column=0,
        sticky="nsew",
        padx=18,
        pady=12
    )

    main_frame.grid_rowconfigure(0, weight=1)
    main_frame.grid_columnconfigure(0, weight=1)

    # ================= CHAT CARD =================

    chat_card = tk.Frame(
        main_frame,
        bg=CARD,
        highlightbackground=BORDER,
        highlightthickness=1
    )

    chat_card.grid(
        row=0,
        column=0,
        sticky="nsew"
    )

    chat_card.grid_rowconfigure(1, weight=1)
    chat_card.grid_columnconfigure(0, weight=1)

    # ================= CHAT HEADER =================

    chat_header = tk.Frame(
        chat_card,
        bg=CARD,
        height=45
    )

    chat_header.grid(
        row=0,
        column=0,
        sticky="ew"
    )

    chat_header.grid_propagate(False)
    chat_header.grid_columnconfigure(0, weight=1)

    tk.Label(
        chat_header,
        text="SECURITY CONVERSATION",
        bg=CARD,
        fg=WHITE,
        font=("Segoe UI", 10, "bold")
    ).grid(
        row=0,
        column=0,
        sticky="w",
        padx=15,
        pady=10
    )

    clear_button = tk.Button(
        chat_header,
        text="Clear Chat",
        command=clear_chat,
        bg="#334155",
        fg=WHITE,
        activebackground="#475569",
        activeforeground=WHITE,
        font=("Segoe UI", 9),
        bd=0,
        padx=12,
        pady=5,
        cursor="hand2"
    )

    clear_button.grid(
        row=0,
        column=1,
        padx=12,
        pady=7
    )

    # ================= CHAT CONTAINER =================

    chat_container = tk.Frame(
        chat_card,
        bg="#0B1120"
    )

    chat_container.grid(
        row=1,
        column=0,
        sticky="nsew",
        padx=12,
        pady=(0, 12)
    )

    chat_container.grid_rowconfigure(0, weight=1)
    chat_container.grid_columnconfigure(0, weight=1)

    # ================= CHAT DISPLAY =================

    chat_display = tk.Text(
        chat_container,
        bg="#0B1120",
        fg=WHITE,
        insertbackground=WHITE,
        font=("Segoe UI", 10),
        wrap="word",
        bd=0,
        padx=15,
        pady=12
    )

    chat_display.grid(
        row=0,
        column=0,
        sticky="nsew"
    )

    # ================= REAL SCROLLBAR =================

    chat_scrollbar = tk.Scrollbar(
        chat_container,
        orient="vertical",
        command=chat_display.yview
    )

    chat_scrollbar.grid(
        row=0,
        column=1,
        sticky="ns"
    )

    chat_display.config(
        yscrollcommand=chat_scrollbar.set
    )

    # ================= MESSAGE STYLES =================

    chat_display.tag_config(
        "user_title",
        foreground="#60A5FA",
        font=("Segoe UI", 9, "bold")
    )

    chat_display.tag_config(
        "user_message",
        foreground="#DBEAFE",
        font=("Segoe UI", 10),
        lmargin1=15,
        lmargin2=15,
        spacing3=8
    )

    chat_display.tag_config(
        "ai_title",
        foreground=CYAN,
        font=("Segoe UI", 9, "bold")
    )

    chat_display.tag_config(
        "ai_message",
        foreground=WHITE,
        font=("Segoe UI", 10),
        lmargin1=15,
        lmargin2=15,
        spacing3=8
    )

    chat_display.config(state="disabled")

    # ================= PROMPT CARD =================

    prompt_card = tk.Frame(
        ai_window,
        bg=CARD,
        highlightbackground=BORDER,
        highlightthickness=1
    )

    prompt_card.grid(
        row=2,
        column=0,
        sticky="ew",
        padx=18,
        pady=(0, 10)
    )

    prompt_card.grid_columnconfigure(0, weight=1)

    tk.Label(
        prompt_card,
        text="Ask PortEngine AI",
        bg=CARD,
        fg=WHITE,
        font=("Segoe UI", 10, "bold")
    ).grid(
        row=0,
        column=0,
        columnspan=2,
        sticky="w",
        padx=15,
        pady=(8, 4)
    )

    # ================= TYPING BOX =================

    prompt_entry = tk.Entry(
        prompt_card,
        bg="#0B1120",
        fg=WHITE,
        insertbackground=WHITE,
        font=("Segoe UI", 11),
        relief="flat"
    )

    prompt_entry.grid(
        row=1,
        column=0,
        sticky="ew",
        padx=(15, 8),
        pady=(0, 12),
        ipady=9
    )

    prompt_entry.bind(
        "<Return>",
        send_prompt
    )

    # ================= SEND BUTTON =================

    send_button = tk.Button(
        prompt_card,
        text="Send",
        command=send_prompt,
        bg="#00C853",
        fg="white",
        activebackground="#00A844",
        activeforeground="white",
        font=("Segoe UI", 10, "bold"),
        bd=0,
        padx=25,
        pady=9,
        cursor="hand2"
    )

    send_button.grid(
        row=1,
        column=1,
        padx=(0, 15),
        pady=(0, 12)
    )

    # ================= FOOTER =================

    footer = tk.Frame(
        ai_window,
        bg=SIDEBAR,
        height=42
    )

    footer.grid(
        row=3,
        column=0,
        sticky="ew"
    )

    footer.grid_propagate(False)
    footer.grid_columnconfigure(0, weight=1)

    tk.Label(
        footer,
        text=(
            "AI responses may require verification. "
            "Only scan systems you own or are authorized to test."
        ),
        bg=SIDEBAR,
        fg=MUTED,
        font=("Segoe UI", 8)
    ).grid(
        row=0,
        column=0,
        sticky="w",
        padx=20,
        pady=11
    )

    close_button = tk.Button(
        footer,
        text="Close",
        bg="#EF4444",
        fg="white",
        activebackground="#DC2626",
        activeforeground="white",
        font=("Segoe UI", 9, "bold"),
        bd=0,
        padx=18,
        pady=5,
        cursor="hand2"
    )

    close_button.grid(
        row=0,
        column=1,
        padx=20,
        pady=6
    )

    # ================= WELCOME MESSAGE =================

    add_message(
        "ai",
        (
            "Welcome to PortEngine AI Security Agent.\n\n"
            "You can ask general questions, request an authorized "
            "network scan using natural language, or ask for analysis "
            "of real PortEngine scan results.\n\n"
            "I should not invent scan findings, open ports, "
            "vulnerabilities, or security evidence."
        )
    )

    # ================= CLEANUP =================

def close_ai_window():
    global ai_window
    global chat_display
    global prompt_entry
    global send_button
    global status_label

    window_to_close = ai_window

    ai_window = None
    chat_display = None
    prompt_entry = None
    send_button = None
    status_label = None

    if window_to_close is not None:
        try:
            if window_to_close.winfo_exists():
                window_to_close.destroy()
        except tk.TclError:
            pass

    # ================= WINDOW =================

    ai_window = tk.Toplevel()

    ai_window.title(
        "PortEngine AI Security Agent"
    )

    ai_window.geometry(
        "950x720"
    )

    ai_window.minsize(
        800,
        600
    )

    ai_window.configure(
        bg=BG
    )


    # ================= HEADER =================

    header = tk.Frame(
        ai_window,
        bg=SIDEBAR,
        height=85
    )

    header.pack(
        fill="x"
    )

    header.pack_propagate(
        False
    )


    title_frame = tk.Frame(
        header,
        bg=SIDEBAR
    )

    title_frame.pack(
        side="left",
        padx=25,
        pady=14
    )


    tk.Label(
        title_frame,
        text="🤖 PORTENGINE AI SECURITY AGENT",
        bg=SIDEBAR,
        fg=CYAN,
        font=("Segoe UI", 19, "bold")
    ).pack(
        anchor="w"
    )


    tk.Label(
        title_frame,
        text=(
            "Ask questions, request scans, "
            "and analyze vulnerabilities"
        ),
        bg=SIDEBAR,
        fg=MUTED,
        font=("Segoe UI", 10)
    ).pack(
        anchor="w",
        pady=(4, 0)
    )


    # ================= STATUS =================

    status_frame = tk.Frame(
        header,
        bg=SIDEBAR
    )

    status_frame.pack(
        side="right",
        padx=25
    )


    status_label = tk.Label(
        status_frame,
        text="● Ready",
        bg=SIDEBAR,
        fg=GREEN,
        font=("Segoe UI", 10, "bold")
    )

    status_label.pack()


    # ================= MAIN CONTENT =================

    main_frame = tk.Frame(
        ai_window,
        bg=BG
    )

    main_frame.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=15
    )


    # ================= CHAT CARD =================

    chat_card = tk.Frame(
        main_frame,
        bg=CARD,
        highlightbackground=BORDER,
        highlightthickness=1
    )

    chat_card.pack(
        fill="both",
        expand=True
    )


    # ================= CHAT HEADER =================

    chat_header = tk.Frame(
        chat_card,
        bg=CARD,
        height=45
    )

    chat_header.pack(
        fill="x"
    )

    chat_header.pack_propagate(
        False
    )


    tk.Label(
        chat_header,
        text="SECURITY CONVERSATION",
        bg=CARD,
        fg=WHITE,
        font=("Segoe UI", 11, "bold")
    ).pack(
        side="left",
        padx=15
    )


    clear_button = tk.Button(
        chat_header,
        text="Clear Chat",
        command=clear_chat,
        bg="#334155",
        fg=WHITE,
        activebackground="#475569",
        activeforeground=WHITE,
        font=("Segoe UI", 9),
        bd=0,
        padx=12,
        pady=5,
        cursor="hand2"
    )

    clear_button.pack(
        side="right",
        padx=12,
        pady=8
    )


    # ================= CHAT AREA =================

    chat_container = tk.Frame(
        chat_card,
        bg=CARD
    )

    chat_container.pack(
        fill="both",
        expand=True,
        padx=12,
        pady=(0, 12)
    )


    chat_scrollbar = tk.Scrollbar(
        chat_container
    )

    chat_scrollbar.pack(
        side="right",
        fill="y"
    )


    chat_display = tk.Text(
        chat_container,
        bg="#0B1120",
        fg=WHITE,
        insertbackground=WHITE,
        font=("Segoe UI", 11),
        wrap="word",
        bd=0,
        padx=15,
        pady=12,
        yscrollcommand=chat_scrollbar.set
    )

    chat_display.pack(
        side="left",
        fill="both",
        expand=True
    )


    chat_scrollbar.config(
        command=chat_display.yview
    )


    # ================= MESSAGE STYLES =================

    chat_display.tag_config(
        "user_title",
        foreground="#60A5FA",
        font=("Segoe UI", 9, "bold")
    )

    chat_display.tag_config(
        "user_message",
        foreground="#DBEAFE",
        font=("Segoe UI", 11),
        lmargin1=15,
        lmargin2=15,
        spacing3=8
    )

    chat_display.tag_config(
        "ai_title",
        foreground=CYAN,
        font=("Segoe UI", 9, "bold")
    )

    chat_display.tag_config(
        "ai_message",
        foreground=WHITE,
        font=("Segoe UI", 11),
        lmargin1=15,
        lmargin2=15,
        spacing3=8
    )

    chat_display.config(
        state="disabled"
    )


    # ================= PROMPT SECTION =================

    prompt_card = tk.Frame(
        main_frame,
        bg=CARD,
        highlightbackground=BORDER,
        highlightthickness=1
    )

    prompt_card.pack(
        fill="x",
        pady=(12, 0)
    )


    tk.Label(
        prompt_card,
        text="Ask PortEngine AI",
        bg=CARD,
        fg=WHITE,
        font=("Segoe UI", 10, "bold")
    ).pack(
        anchor="w",
        padx=15,
        pady=(10, 5)
    )


    input_frame = tk.Frame(
        prompt_card,
        bg=CARD
    )

    input_frame.pack(
        fill="x",
        padx=15,
        pady=(0, 12)
    )


    prompt_entry = tk.Entry(
        input_frame,
        bg="#0B1120",
        fg=WHITE,
        insertbackground=WHITE,
        font=("Segoe UI", 11),
        relief="flat"
    )

    prompt_entry.pack(
        side="left",
        fill="x",
        expand=True,
        ipady=10
    )


    prompt_entry.bind(
        "<Return>",
        send_prompt
    )


    send_button = tk.Button(
        input_frame,
        text="Send",
        command=send_prompt,
        bg="#00C853",
        fg="white",
        activebackground="#00A844",
        activeforeground="white",
        font=("Segoe UI", 10, "bold"),
        bd=0,
        padx=24,
        pady=10,
        cursor="hand2"
    )

    send_button.pack(
        side="right",
        padx=(10, 0)
    )


    # ================= FOOTER =================

    footer = tk.Frame(
        ai_window,
        bg=SIDEBAR,
        height=45
    )

    footer.pack(
        fill="x"
    )

    footer.pack_propagate(
        False
    )


    tk.Label(
        footer,
        text=(
            "AI responses may require verification. "
            "Only scan systems you own or are authorized to test."
        ),
        bg=SIDEBAR,
        fg=MUTED,
        font=("Segoe UI", 9)
    ).pack(
        side="left",
        padx=20
    )


    close_button = tk.Button(
        footer,
        text="Close",
        command=ai_window.destroy,
        bg="#EF4444",
        fg="white",
        activebackground="#DC2626",
        activeforeground="white",
        font=("Segoe UI", 9, "bold"),
        bd=0,
        padx=18,
        pady=6,
        cursor="hand2"
    )

    close_button.pack(
        side="right",
        padx=20,
        pady=7
    )


    # ================= WELCOME MESSAGE =================

    add_message(
        "ai",
        (
            "Welcome to PortEngine AI Security Agent.\n\n"
            "You can ask me general questions, request a network scan "
            "using natural language, or ask me to analyze your scan results.\n\n"
            "Examples:\n"
            "• What is port scanning?\n"
            "• Scan localhost ports 1 to 100 using TCP\n"
            "• Analyze my latest scan results"
        )
    )


    # ================= WINDOW CLEANUP =================

    def close_ai_window():

        global ai_window

        ai_window.destroy()

        ai_window = None


    close_button.config(
        command=close_ai_window
    )

    ai_window.protocol(
        "WM_DELETE_WINDOW",
        close_ai_window
    )


    prompt_entry.focus_set()