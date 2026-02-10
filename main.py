import tkinter as tk
from tkinter import messagebox, scrolledtext
import requests
import json
import os
import certifi

# --- MAC SECURITY FIX ---
# Forces Python to use the correct security certificates for Mac internet connections
os.environ['SSL_CERT_FILE'] = certifi.where()

# --- CONFIGURATION ---
OFFLINE_FILE = "medical_cache.json"
NIGHT_BG = "#121212"      # Dark background for eye comfort
DIM_WHITE = "#D0D0D0"     # Soft light-grey boxes (anti-glare)
MED_BLUE = "#1A73E8"      # Accent Blue
BLACK = "#000000"         # High-visibility Black

# Internal Database: Guaranteed to work with NO internet
PRELOADED = {
    "diabetes": "A chronic disease that occurs when the pancreas does not produce enough insulin.",
    "gingivitis": "Inflammation of the gums, usually caused by plaque buildup.",
    "cavity": "Permanently damaged areas in the hard surface of your teeth.",
    "asthma": "A condition in which your airways narrow and swell.",
    "influenza": "A viral infection that attacks your respiratory system.",
    "scoliosis": "A sideways curvature of the spine often diagnosed in adolescents.",
    "migraine": "A headache that can cause severe throbbing pain or pulsing."
}

# --- FUNCTIONS ---

def load_local_db():
    """Loads saved searches and merges them with preloaded data."""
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
    """Saves new discoveries from the web into the local JSON file."""
    db = load_local_db()
    db[name.lower()] = info
    with open(OFFLINE_FILE, "w") as f:
        json.dump(db, f, indent=4)

def format_output(source, name, info):
    """Displays the result in the text area with bold black formatting."""
    display_area.configure(state='normal')
    display_area.delete(1.0, tk.END)
    header = f"● SOURCE: {source}\n● CONDITION: {name.upper()}\n"
    separator = "━" * 40 + "\n"
    display_area.insert(tk.END, header + separator + info)
    display_area.configure(state='disabled')

def quick_search(disease_name):
    """Allows example buttons to trigger a search immediately."""
    entry_disease.delete(0, tk.END)
    entry_disease.insert(0, disease_name)
    fetch_disease_info()

def fetch_disease_info(event=None):
    """Main collaborative logic: Try Online first, failover to Offline."""
    name = entry_disease.get().strip()
    if not name:
        messagebox.showwarning("Input Error", "Please enter a condition.")
        return

    # 1. ATTEMPT ONLINE JSON FIRST
    try:
        headers = {'User-Agent': 'SOLO_Med_App/1.0'}
        formatted_name = name.title().replace(' ', '_')
        api_url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{formatted_name}"
        
        # 3-second timeout ensures the app switches to offline mode quickly if no WiFi
        response = requests.get(api_url, headers=headers, timeout=3, verify=certifi.where())
        
        if response.status_code == 200:
            data = response.json()
            summary = data.get("extract", "No summary available.")
            save_to_local_db(name, summary)
            format_output("LIVE ONLINE JSON (🌐)", formatted_name, summary)
            return 
    except:
        pass # Silence errors to allow immediate fallback

    # 2. ATTEMPT OFFLINE FALLBACK
    local_db = load_local_db()
    if name.lower() in local_db:
        format_output("OFFLINE FALLBACK (💾)", name, local_db[name.lower()])
    else:
        format_output("NOT FOUND", name, "⚠️ OFFLINE STATUS: This condition is not in the internal library. Please connect to WiFi once to download this record.")

# --- UI SETUP ---
root = tk.Tk()
root.title("SOLO Disease Scout")
root.geometry("550x880")
root.configure(bg=NIGHT_BG)

# Logo Area
logo_canvas = tk.Canvas(root, width=150, height=130, bg=NIGHT_BG, highlightthickness=0)
logo_canvas.pack(pady=10)
logo_canvas.create_oval(20, 10, 130, 120, fill=MED_BLUE, outline="#444444", width=2)
logo_canvas.create_text(75, 65, text="SOLO 🔬", fill=DIM_WHITE, font=("Arial", 24, "bold"))

# Search Bar Area
frame = tk.Frame(root, bg=DIM_WHITE, padx=20, pady=20, highlightthickness=4, highlightbackground=BLACK)
frame.pack(padx=30, pady=10, fill="x")

tk.Label(frame, text="ENTER CONDITION:", font=("Arial", 12, "bold"), bg=DIM_WHITE, fg=BLACK).pack(anchor="w")
entry_disease = tk.Entry(frame, font=("Arial", 16, "bold"), bg="#BDBDBD", fg=BLACK, insertbackground=BLACK, borderwidth=0)
entry_disease.pack(fill="x", pady=10)
entry_disease.bind("<Return>", fetch_disease_info)

# Example Buttons Bar
example_label = tk.Label(root, text="QUICK EXAMPLES (CLICK TO TEST):", font=("Arial", 10, "bold"), bg=NIGHT_BG, fg="#888888")
example_label.pack(pady=5)

example_frame = tk.Frame(root, bg=NIGHT_BG)
example_frame.pack()

# Create example buttons for the user
for ex in ["Diabetes", "Asthma", "Cavity", "Scoliosis"]:
    btn_ex = tk.Button(example_frame, text=ex, font=("Arial", 10, "bold"), 
                       command=lambda name=ex: quick_search(name), 
                       highlightbackground=NIGHT_BG, fg=BLACK)
    btn_ex.pack(side="left", padx=5)

# Main Scan Button
btn_main = tk.Button(root, text="COLLABORATIVE SCAN", command=fetch_disease_info, 
                     highlightbackground=NIGHT_BG, fg=BLACK, font=("Arial", 14, "bold"), height=2)
btn_main.pack(pady=20, padx=30, fill="x")

# Output/Result Area
display_area = scrolledtext.ScrolledText(root, font=("Arial", 14, "bold"), bg=DIM_WHITE, fg=BLACK, 
                                         wrap=tk.WORD, height=18, highlightthickness=5, highlightbackground=BLACK)
display_area.pack(padx=30, pady=15, fill="both")
display_area.configure(state='disabled')

root.mainloop()