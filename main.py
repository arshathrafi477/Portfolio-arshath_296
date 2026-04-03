from tkinter import *
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import os, sys
from datetime import datetime
import platform
import tempfile
import webbrowser

# ==========================================================
# EXE SAFE PATH
# ==========================================================
def resource_path(path):
    if getattr(sys, 'frozen', False):
        return os.path.join(sys._MEIPASS, path)
    return os.path.join(os.path.abspath("."), path)

BASE_DIR = sys._MEIPASS if getattr(sys, 'frozen', False) else os.path.dirname(os.path.abspath(__file__))

APP_NAME = "Emax Mobiles Billing Software"
SAVE_FOLDER = os.path.join(BASE_DIR, "Bills")
os.makedirs(SAVE_FOLDER, exist_ok=True)

LOGO_PATH = resource_path("Emax.png")

# ==========================================================
# MAIN WINDOW
# ==========================================================
root = Tk()
root.withdraw()
root.title(APP_NAME)
root.geometry("1050x650")
root.configure(bg="#f2f2f2")

try:
    root.iconphoto(True, PhotoImage(file=LOGO_PATH))
except:
    pass

# ==========================================================
# SPLASH SCREEN
# ==========================================================
def start_main():
    splash.destroy()
    root.deiconify()

splash = Toplevel(root)
splash.overrideredirect(True)
splash.geometry("450x300+500+200")
splash.configure(bg="white")

try:
    splash_img = ImageTk.PhotoImage(Image.open(LOGO_PATH).resize((110, 110)))
    Label(splash, image=splash_img, bg="white").pack(pady=15)
except:
    Label(splash, text="EMAX", font=("Arial", 28, "bold"), fg="orange", bg="white").pack(pady=20)

Label(splash, text="EMAX MOBILES", font=("Arial", 20, "bold"), fg="#ff6600", bg="white").pack()
status = Label(splash, text="Loading...", bg="white")
status.pack(pady=10)

progress = ttk.Progressbar(splash, length=300, mode="determinate")
progress.pack()

def load(i=0):
    progress["value"] = i
    if i < 100:
        splash.after(30, load, i+1)
    else:
        start_main()

splash.after(100, load)

# ==========================================================
# HEADER
# ==========================================================
header = Frame(root, bg="white", height=90)
header.pack(fill=X)

Label(header, text="EMAX MOBILES", font=("Arial", 24, "bold"),
      bg="white", fg="#ff6600").place(x=100, y=20)

time_lbl = Label(header, bg="white", font=("Arial", 11))
time_lbl.place(x=820, y=35)

def update_time():
    time_lbl.config(text=datetime.now().strftime("%d-%m-%Y  %H:%M:%S"))
    time_lbl.after(1000, update_time)

update_time()

# ==========================================================
# VARIABLES
# ==========================================================
customer_name = StringVar()
bill_no = StringVar(value="EMX" + datetime.now().strftime("%H%M%S"))
item_name = StringVar()
price = StringVar()
qty = StringVar(value="1")
items = []

# ==========================================================
# LEFT PANEL
# ==========================================================
left = Frame(root, bd=2, relief=RIDGE)
left.place(x=10, y=90, width=350, height=550)

def lbl_entry(text, var):
    Label(left, text=text).pack(pady=4)
    Entry(left, textvariable=var).pack(fill=X, padx=10)

lbl_entry("Customer Name", customer_name)
lbl_entry("Bill No", bill_no)
lbl_entry("Item Name", item_name)
lbl_entry("Price", price)
lbl_entry("Quantity", qty)

# ==========================================================
# BILL AREA
# ==========================================================
right = Frame(root, bd=2, relief=RIDGE)
right.place(x=370, y=90, width=720, height=550)

Label(right, text="A4 BILL PREVIEW", font=("Arial", 14, "bold")).pack()

scroll = Scrollbar(right)
scroll.pack(side=RIGHT, fill=Y)

bill_area = Text(right, font=("Courier New", 11), yscrollcommand=scroll.set)
bill_area.pack(fill=BOTH, expand=True)
scroll.config(command=bill_area.yview)

line = "{:<18}{:>8}{:>6}{:>10}\n"

# ==========================================================
# FUNCTIONS
# ==========================================================
def add_item():
    try:
        p = float(price.get())
        q = int(qty.get())
    except:
        messagebox.showerror("Error", "Invalid price or quantity")
        return

    if not item_name.get():
        messagebox.showerror("Error", "Enter item name")
        return

    items.append((item_name.get(), p, q, p*q))
    item_name.set("")
    price.set("")
    qty.set("1")

def generate_bill():
    if not customer_name.get() or not items:
        messagebox.showerror("Error", "Missing details")
        return

    bill_area.delete("1.0", END)

    total = 0
    bill_area.insert(END, "        EMAX MOBILES\n")
    bill_area.insert(END, "-"*60+"\n")
    bill_area.insert(END, f"Customer : {customer_name.get()}\n")
    bill_area.insert(END, f"Bill No  : {bill_no.get()}\n")
    bill_area.insert(END, f"Date     : {datetime.now().strftime('%d-%m-%Y')}\n")
    bill_area.insert(END, "-"*60+"\n")
    bill_area.insert(END, line.format("Item", "Price", "Qty", "Total"))
    bill_area.insert(END, "-"*60+"\n")

    for n,p,q,t in items:
        bill_area.insert(END, line.format(n[:18], f"{p:.2f}", q, f"{t:.2f}"))
        total += t

    bill_area.insert(END, "-"*60+"\n")
    bill_area.insert(END, f"{'TOTAL':>50}{total:>10.2f}\n")
    bill_area.insert(END, "-"*60+"\n")

# ==========================================================
# SAVE & PRINT (HTML)
# ==========================================================
def save_and_print():
    content = bill_area.get("1.0", END).strip()
    if not content:
        messagebox.showerror("Error", "No bill to print!")
        return

    html = f"""
    <html>
    <head>
        <title>Emax Mobiles Bill</title>
        <style>
            body {{
                font-family: Consolas, monospace;
                white-space: pre;
                font-size: 14px;
                margin: 20px;
            }}
        </style>
    </head>
    <body>
{content}
    </body>
    </html>
    """

    file_path = os.path.join(tempfile.gettempdir(), f"{bill_no.get()}.html")
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(html)

    webbrowser.open(f"file:///{file_path}")

def clear_all():
    customer_name.set("")
    bill_no.set("EMX" + datetime.now().strftime("%H%M%S"))
    item_name.set("")
    price.set("")
    qty.set("1")
    items.clear()
    bill_area.delete("1.0", END)

# ==========================================================
# BUTTONS
# ==========================================================
Button(left, text="Add Item", bg="green", fg="white", command=add_item)\
    .pack(fill=X, padx=20, pady=6)

Button(left, text="Generate Bill", bg="blue", fg="white", command=generate_bill)\
    .pack(fill=X, padx=20, pady=6)

Button(left, text="Save & Print", bg="darkblue", fg="white", command=save_and_print)\
    .pack(fill=X, padx=20, pady=6)

Button(left, text="Clear All", bg="red", fg="white", command=clear_all)\
    .pack(fill=X, padx=20, pady=6)

# ==========================================================
# MAIN LOOP
# ==========================================================
root.mainloop()
