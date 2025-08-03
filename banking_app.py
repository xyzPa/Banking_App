import tkinter as tk
from tkinter import messagebox
from typing import Optional, Dict

# ---- core account class ----
class BankAccount:
    def __init__(self, account_number: int, name: str, balance: int = 0):
        self.account_number = account_number
        self.name = name
        self.balance = balance

    def deposit(self, amount: int):
        self.balance += amount

    def withdraw(self, amount: int) -> bool:
        if amount > self.balance:
            return False
        self.balance -= amount
        return True


# ---- main application ----
class BankingApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Banking System")
        # start maximized (Windows-friendly)
        try:
            self.state("zoomed")
        except Exception:
            self.attributes("-zoomed", True)
        self.bind("<F11>", lambda e: self.toggle_fullscreen())
        self.bind("<Escape>", lambda e: self.exit_fullscreen())
        self._fullscreen = False

        self.account: BankAccount | None = None

        # container for frames
        self.container = tk.Frame(self)
        self.container.pack(fill="both", expand=True)

        # instantiate pages
        self.create_frame = CreateAccountFrame(parent=self.container, controller=self)
        self.dashboard_frame = DashboardFrame(parent=self.container, controller=self)

        self.create_frame.grid(row=0, column=0, sticky="nsew")
        self.dashboard_frame.grid(row=0, column=0, sticky="nsew")

        self.show_create_page()

    def toggle_fullscreen(self):
        self._fullscreen = not self._fullscreen
        self.attributes("-fullscreen", self._fullscreen)

    def exit_fullscreen(self):
        if self._fullscreen:
            self._fullscreen = False
            self.attributes("-fullscreen", False)

    def show_create_page(self):
        self.account = None
        self.create_frame.reset()
        self.create_frame.tkraise()

    def show_dashboard(self):
        self.dashboard_frame.refresh()
        self.dashboard_frame.tkraise()


# ---- create account page ----
class CreateAccountFrame(tk.Frame):
    def __init__(self, parent, controller: BankingApp):
        super().__init__(parent)
        self.controller = controller
        self.build()

    def build(self):
        tk.Label(self, text="Create Account", font=("Segoe UI", 20, "bold")).pack(pady=(30, 15))

        form = tk.Frame(self)
        form.pack(pady=5)

        tk.Label(form, text="Account Number:", anchor="e", width=15).grid(row=0, column=0, padx=5, pady=6)
        self.entry_acc = tk.Entry(form, width=30)
        self.entry_acc.grid(row=0, column=1, padx=5, pady=6)

        tk.Label(form, text="Name:", anchor="e", width=15).grid(row=1, column=0, padx=5, pady=6)
        self.entry_name = tk.Entry(form, width=30)
        self.entry_name.grid(row=1, column=1, padx=5, pady=6)

        tk.Button(self, text="Create Account", width=20, command=self.create_account).pack(pady=(10, 5))

    def reset(self):
        self.entry_acc.delete(0, tk.END)
        self.entry_name.delete(0, tk.END)

    def create_account(self):
        acc_str = self.entry_acc.get().strip()
        name = self.entry_name.get().strip()
        if not acc_str:
            messagebox.showerror("Error", "Account number is required.")
            return
        if not name:
            messagebox.showerror("Error", "Name is required.")
            return
        try:
            acc_num = int(acc_str)
        except ValueError:
            messagebox.showerror("Error", "Account number must be an integer.")
            return

        self.controller.account = BankAccount(acc_num, name, balance=0)
        messagebox.showinfo("Success", f"Account created for {name} with balance 0.")
        self.controller.show_dashboard()


# ---- dashboard page ----
class DashboardFrame(tk.Frame):
    def __init__(self, parent, controller: BankingApp):
        super().__init__(parent)
        self.controller = controller
        self.build()

    def build(self):
        tk.Label(self, text="Account Dashboard", font=("Segoe UI", 20, "bold")).pack(pady=(25, 10))

        self.info_label = tk.Label(self, text="", font=("Segoe UI", 12))
        self.info_label.pack(pady=(0, 12))

        frame = tk.Frame(self)
        frame.pack(pady=5, padx=10)

        # Deposit section
        dep_frame = tk.LabelFrame(frame, text="Deposit", padx=12, pady=12)
        dep_frame.grid(row=0, column=0, padx=20, pady=5)
        tk.Label(dep_frame, text="Amount:").grid(row=0, column=0, sticky="e")
        self.entry_dep = tk.Entry(dep_frame, width=16)
        self.entry_dep.grid(row=0, column=1, padx=6)
        tk.Button(dep_frame, text="Deposit", width=14, command=self.do_deposit).grid(row=1, column=0, columnspan=2, pady=(8,0))

        # Withdraw section
        wit_frame = tk.LabelFrame(frame, text="Withdraw", padx=12, pady=12)
        wit_frame.grid(row=0, column=1, padx=20, pady=5)
        tk.Label(wit_frame, text="Amount:").grid(row=0, column=0, sticky="e")
        self.entry_wit = tk.Entry(wit_frame, width=16)
        self.entry_wit.grid(row=0, column=1, padx=6)
        tk.Button(wit_frame, text="Withdraw", width=14, command=self.do_withdraw).grid(row=1, column=0, columnspan=2, pady=(8,0))

        action = tk.Frame(self)
        action.pack(pady=12)
        tk.Button(action, text="View Balance", width=16, command=self.view_balance).grid(row=0, column=0, padx=10)
        tk.Button(action, text="Logout", width=16, command=self.logout).grid(row=0, column=1, padx=10)

        self.feedback = tk.Label(self, text="", font=("Segoe UI", 11))
        self.feedback.pack(pady=(5,0))

    def refresh(self):
        acc = self.controller.account
        if not acc:
            return
        self.info_label.config(text=f"Account#: {acc.account_number} | Name: {acc.name}")
        self.feedback.config(text="")

    def do_deposit(self):
        acc = self.controller.account
        if not acc:
            return
        amt_str = self.entry_dep.get().strip()
        if not amt_str:
            self.feedback.config(text="Enter deposit amount.", fg="red")
            return
        try:
            amt = int(amt_str)
        except ValueError:
            self.feedback.config(text="Deposit must be an integer.", fg="red")
            return
        if amt <= 0:
            self.feedback.config(text="Deposit must be positive.", fg="red")
            return
        acc.deposit(amt)
        self.feedback.config(text=f"Deposited {amt} successfully.", fg="green")
        self.entry_dep.delete(0, tk.END)

    def do_withdraw(self):
        acc = self.controller.account
        if not acc:
            return
        amt_str = self.entry_wit.get().strip()
        if not amt_str:
            self.feedback.config(text="Enter withdraw amount.", fg="red")
            return
        try:
            amt = int(amt_str)
        except ValueError:
            self.feedback.config(text="Withdraw must be an integer.", fg="red")
            return
        if amt <= 0:
            self.feedback.config(text="Withdraw must be positive.", fg="red")
            return
        success = acc.withdraw(amt)
        if not success:
            self.feedback.config(text="Insufficient balance.", fg="red")
        else:
            self.feedback.config(text=f"Withdrew {amt} successfully.", fg="green")
        self.entry_wit.delete(0, tk.END)

    def view_balance(self):
        acc = self.controller.account
        if not acc:
            return
        # show balance in the same feedback area instead of popup
        self.feedback.config(text=f"Current balance: {acc.balance}", fg="black")

    def logout(self):
        self.controller.show_create_page()


# ---- run ----
if __name__ == "__main__":
    app = BankingApp()
    app.mainloop()