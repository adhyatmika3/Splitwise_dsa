import tkinter as tk
import tkinter.ttk as ttk
from tkinter import messagebox
import subprocess, os

def get_users():
    try:
        with open("state.txt") as f:
            n = int(f.readline())
            return [f.readline().strip() for _ in range(n)]
    except:
        return []

def get_balances_and_names():
    users = get_users()
    balances = []
    if os.path.exists("balances.txt"):
        with open("balances.txt") as f:
            for line in f:
                if ":" in line:
                    n, b = line.strip().split(":")
                    balances.append(float(b))
    return users, balances

def update_gui():
    users = get_users()
    users_list.delete(0,tk.END)
    for u in users:
        users_list.insert(tk.END, u)
    payer_combo['values'] = users
    if users:
        payer_combo.current(0)
    part_list.delete(0,tk.END)
    for u in users:
        part_list.insert(tk.END, u)
    bal_list.delete(0,tk.END)
    if os.path.exists("balances.txt"):
        with open("balances.txt") as f:
            for line in f:
                bal_list.insert(tk.END,line.strip())
    exp_list.delete(0,tk.END)
    if os.path.exists("history.txt"):
        with open("history.txt") as f:
            for line in f:
                exp_list.insert(tk.END,line.strip())
    update_settle()

def add_user():
    n = user_input.get().strip()
    if n:
        subprocess.call([os.path.abspath("splitwise_final.exe"),"add_user",n])
        user_input.delete(0,tk.END)
        update_gui()

def add_expense():
    users = get_users()
    if not users: return
    payer_i = payer_combo.current()
    part_idxs = list(part_list.curselection())
    if payer_i not in part_idxs:
        part_idxs.append(payer_i)
    amt = amount_input.get()
    desc = desc_input.get()
    if payer_i==-1 or not part_idxs or not amt.strip():
        messagebox.showerror("Missing info","Fill all fields and select at least one participant.")
        return
    cmd = [os.path.abspath("splitwise_final.exe"),"add_expense",str(payer_i),amt,desc]+[str(i) for i in part_idxs]
    subprocess.call(cmd)
    clear_expense()
    update_gui()

def clear_expense():
    amount_input.delete(0,tk.END)
    desc_input.delete(0,tk.END)
    part_list.selection_clear(0,tk.END)
    if payer_combo['values']:
        payer_combo.current(0)

def clear_all():
    subprocess.call([os.path.abspath("splitwise_final.exe"),"clear_all"])
    for fname in ["state.txt", "balances.txt", "history.txt"]:
        try:
            os.remove(fname)
        except FileNotFoundError:
            pass
    user_input.delete(0,tk.END)
    clear_expense()
    update_gui()

def update_settle():
    users, balances = get_balances_and_names()
    result = []
    debtors = [[i, -balances[i]] for i in range(len(balances)) if balances[i] < -1e-8]
    creditors = [[i, balances[i]] for i in range(len(balances)) if balances[i] > 1e-8]
    i, j = 0, 0
    while i < len(debtors) and j < len(creditors):
        d_idx, d_amt = debtors[i]
        c_idx, c_amt = creditors[j]
        pay = min(d_amt, c_amt)
        result.append(f"{users[d_idx]} pays {users[c_idx]} ₹{pay:.2f}")
        debtors[i][1] -= pay
        creditors[j][1] -= pay
        if abs(debtors[i][1]) < 1e-8: i += 1
        if abs(creditors[j][1]) < 1e-8: j += 1
    settle_list['state'] = 'normal'
    settle_list.delete(1.0, tk.END)
    for s in result:
        settle_list.insert(tk.END, s+'\n')
    if not result:
        settle_list.insert(tk.END, "Everyone is settled!")
    settle_list['state'] = 'disabled'

root = tk.Tk()
root.title("Splitwise")
root.configure(bg="#e9f2fe")
root.geometry("950x770")
root.resizable(False, False)

mainframe = tk.Frame(root, bg="#e9f2fe")
mainframe.grid(row=0, column=0, sticky="nsew",padx=10,pady=8)

hdr = tk.Label(mainframe, text="💸 Splitwise", bg="#278C59", fg="white",
               font=("Segoe UI",24,"bold"), anchor="center")
hdr.grid(row=0, column=0, columnspan=4, sticky="ew", pady=(0,15), ipady=8)

fu = tk.LabelFrame(mainframe, text="👤 Add User", font=("Segoe UI",13,"bold"),
                   fg="#166266", bg="#d0ebfa", bd=3)
fu.grid(row=1, column=0, padx=(10,30), pady=(0,12), sticky="nw", rowspan=2)
user_input = tk.Entry(fu, font=("Segoe UI",11), width=18)
user_input.grid(row=0, column=0, pady=6, padx=(6,0))
btnu = tk.Button(fu, text="Add User", command=add_user, bg="#2D9C5C", fg="white",
                 font=("Segoe UI",10,"bold"),width=10)
btnu.grid(row=0, column=1, padx=5, pady=6)
users_list = tk.Listbox(fu, font=("Segoe UI",10), height=7, width=27)
users_list.grid(row=1, column=0, columnspan=2, pady=(7,8), padx=6)

fe = tk.LabelFrame(mainframe,text="🧾 Add Expense", font=("Segoe UI",13,"bold"),
                   fg="#a4500c", bg="#fff6e5", bd=3)
fe.grid(row=1, column=1, columnspan=3, sticky="n",padx=(0,10))
tk.Label(fe, text="Payer:", bg="#fff6e5").grid(row=0,column=0,padx=6,pady=5,sticky="e")
payer_combo = ttk.Combobox(fe, font=("Segoe UI",10), width=12, state="readonly")
payer_combo.grid(row=0,column=1,pady=5,sticky="w")
tk.Label(fe, text="Amount:", bg="#fff6e5").grid(row=0,column=2,sticky="e",padx=7)
amount_input = tk.Entry(fe,font=("Segoe UI",10), width=13)
amount_input.grid(row=0,column=3,sticky="w",padx=1)
tk.Label(fe, text="Description:", bg="#fff6e5").grid(row=1,column=0,sticky="e",padx=6)
desc_input = tk.Entry(fe,font=("Segoe UI",10),width=30)
desc_input.grid(row=1,column=1,sticky="w",pady=2)
tk.Label(fe, text="Participants:", bg="#fff6e5").grid(row=1, column=2, sticky="ne",padx=7)
part_list = tk.Listbox(fe,selectmode="multiple",height=3,font=("Segoe UI",10), width=20)
part_list.grid(row=1,column=3,padx=1, pady=7)
btne = tk.Button(fe, text="Add Expense", command=add_expense, bg="#f4933b",
                 fg="white", font=("Segoe UI",10,"bold"),width=12)
btne.grid(row=2,column=1, pady=6,sticky="e")
btncl = tk.Button(fe, text="Clear", command=clear_expense, width=10)
btncl.grid(row=2,column=3, pady=6, sticky="w")

ehist = tk.Label(mainframe, text="📜 Expense History", font=("Segoe UI",14,"bold"),
                 fg="#227044", bg="#e3faed")
ehist.grid(row=3,column=0, columnspan=2, sticky="w",padx=8)
exp_list = tk.Listbox(mainframe, font=("Segoe UI",10), height=7, width=59)
exp_list.grid(row=4,column=0,columnspan=2, padx=10,sticky="w")

ebal = tk.Label(mainframe, text="💼 User Balances", font=("Segoe UI",14,"bold"),
                fg="#227044", bg="#e3faed" )
ebal.grid(row=3,column=2,columnspan=2, sticky="w")
bal_list = tk.Listbox(mainframe, font=("Segoe UI",11,"bold"), height=7, width=28)
bal_list.grid(row=4,column=2,columnspan=2, sticky="w", padx=10)

settlelbl = tk.Label(mainframe, text="🤝 Who Pays Whom To Settle", font=("Segoe UI",13,"bold"),
                fg="#8a4100", bg="#e3faed" )
settlelbl.grid(row=6,column=0,columnspan=4, sticky="w",padx=8, pady=(16,5))
settle_list = tk.Text(mainframe, font=("Segoe UI",11), height=3, width=80, wrap=tk.WORD)
settle_list.grid(row=7,column=0,columnspan=4,sticky="w",padx=10)
settle_list.config(state="disabled")

# --- CLEAR ALL BUTTON: center bottom (using grid) ---
clearb = tk.Button(mainframe, text="Clear All", command=clear_all, bg="#e74c3c", fg="white",
                   font=("Segoe UI",12,"bold"),width=13)
clearb.grid(row=8, column=0, columnspan=4, pady=(26,12), sticky="s")


update_gui()
root.mainloop()
