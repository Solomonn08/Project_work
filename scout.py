import tkinter as tk
from tkinter import messagebox, scrolledtext
import requests
import json
import os
import certifi

# --- MAC SECURITY FIX ---
os.environ['SSL_CERT_FILE'] = certifi.where()

# --- CONFIGURATION ---
OFFLINE_FILE = "medical_cache.json"
NIGHT_BG = "#121212"      # Very dark background
DIM_WHITE = "#D0D0D0"     # Soft grey for boxes (no glare)
MED_BLUE = "#1A73E8"      
BLACK = "#000000"         

# Built-in data for total offline use
PRELOADED = {
    "diabetes": "A chronic disease that occurs when the pancreas does not produce enough insulin.",
    "gingivitis": "Inflammation of the gums, usually caused by plaque buildup.",
    "cavity": "Permanently damaged areas in the hard surface of your teeth.",
    "asthma": "A condition in which your airways narrow and swell.",
    "influenza": "A viral infection that attacks your respiratory system.",
}

# --- FUNCTIONS ---

def load_local_db():
    if not os.path.exists(OFFLINE_FILE):
        return PRELOADED
    try:
        with open(OFFLINE_FILE, "r") as f:
            data = json.load(f)
            merged = PRELOADED.copy()
            merged.update(data)
            return merged
    except:
        return PRELOADED

def save_to_local_db(name, info):
    db = load_local_db()
    db[name.lower()] = info
    with open(OFFLINE_FILE, "w") as f:
        json.dump(db, f, indent=4)

def format_output(source, name, info):
    display_area.configure(state='normal')
    display_area.delete(1.0, tk.END)
    header = f"● SOURCE: {source}\n● CONDITION: {name.upper()}\n"
    separator = "━" * 40 + "\n"
    display_area.insert(tk.END, header + separator + info)
    display_area.configure(state='disabled')

def fetch_disease_info(event=None):
    name = entry_disease.get().strip()
    if not name:
        messagebox.showwarning("Input Error", "Please enter a disease.")
        return

    # --- ATTEMPT 1: ONLINE JSON FIRST ---
    try:
        headers = {'User-Agent': 'SOLO_Med_App/1.0'}
        formatted_name = name.title().replace(' ', '_')
        api_url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{formatted_name}"
        
        # 3-second timeout ensures it fails fast if offline
        response = requests.get(api_url, headers=headers, timeout=3, verify=certifi.where())
        
        if response.status_code == 200:
            data = response.json()
            summary = data.get("extract", "No summary available.")
            save_to_local_db(name, summary)
            format_output("LIVE ONLINE JSON (🌐)", formatted_name, summary)
            return 
    except:
        pass # If online fails, we move to the fallback automatically

    # --- ATTEMPT 2: OFFLINE FALLBACK ---
    local_db = load_local_db()
    if name.lower() in local_db:
        format_output("OFFLINE FALLBACK (💾)", name, local_db[name.lower()])
    else:
        format_output("NOT FOUND", name, "⚠️ NO INTERNET.\n\nCondition not found in internal library. Please connect to WiFi once to search this term.")

# --- UI SETUP ---
root = tk.Tk()
root.title("SOLO Disease Scout")
root.geometry("550x850")
root.configure(bg=NIGHT_BG)

# Logo Section
logo_canvas = tk.Canvas(root, width=150, height=130, bg=NIGHT_BG, highlightthickness=0)
logo_canvas.pack(pady=10)
logo_canvas.create_oval(20, 10, 130, 120, fill=MED_BLUE, outline="#444444", width=2)
logo_canvas.create_text(75, 65, text="SOLO 🔬", fill=DIM_WHITE, font=("Arial", 24, "bold"))

# Search Frame
frame = tk.Frame(root, bg=DIM_WHITE, padx=20, pady=20, highlightthickness=4, highlightbackground=BLACK)
frame.pack(padx=30, pady=10, fill="x")

tk.Label(frame, text="ENTER CONDITION:", font=("Arial", 12, "bold"), bg=DIM_WHITE, fg=BLACK).pack(anchor="w")
entry_disease = tk.Entry(frame, font=("Arial", 16, "bold"), bg="#BDBDBD", fg=BLACK, insertbackground=BLACK, borderwidth=0)
entry_disease.pack(fill="x", pady=10)
entry_disease.bind("<Return>", fetch_disease_info)

# Action Button
btn_main = tk.Button(root, text="COLLABORATIVE SCAN", command=fetch_disease_info, highlightbackground=NIGHT_BG, fg=BLACK, font=("Arial", 14, "bold"), height=2)
btn_main.pack(pady=20, padx=30, fill="x")

# Output Section
display_area = scrolledtext.ScrolledText(root, font=("Arial", 14, "bold"), bg=DIM_WHITE, fg=BLACK, wrap=tk.WORD, height=18, highlightthickness=5, highlightbackground=BLACK)
display_area.pack(padx=30, pady=15, fill="both")
display_area.configure(state='disabled')

root.mainloop()
