import tkinter as tk
from tkinter import simpledialog, messagebox
from tkinter import ttk
import pickle
import os

class User:
    def __init__(self, username, password, pin, balance=0):
        self.username = username
        self.password = password
        self.pin = pin
        self.balance = balance
        self.transactions = []

class ATM:
    MAX_DEPOSIT_AMOUNT = 50000
    DATA_FILE = "users.pkl"

    def __init__(self):
        self.users = self.load_users()
        self.current_user = None

    def save_users(self):
        with open(self.DATA_FILE, "wb") as f:
            pickle.dump(self.users, f)

    def load_users(self):
        if os.path.exists(self.DATA_FILE):
            with open(self.DATA_FILE, "rb") as f:
                return pickle.load(f)
        return {}

    def create_account(self, username, password, pin):
        if username not in self.users:
            new_user = User(username, password, pin)
            self.users[username] = new_user
            self.save_users()
            return f"Account created for {username}."
        else:
            return f"Account with username {username} already exists."

    def login(self, username, password, pin):
        if username in self.users:
            user = self.users[username]
            if user.password == password and user.pin == pin:
                self.current_user = user
                return f"User {username} logged in."
        return "Invalid credentials. Try again."

    def deposit(self, amount):
        if isinstance(self.current_user, User):
            if amount <= self.MAX_DEPOSIT_AMOUNT:
                self.current_user.balance += amount
                self.current_user.transactions.append(f"Deposited ${amount}")
                self.save_users()
                return f"Deposited ${amount}. New balance: ${self.current_user.balance}"
            else:
                return f"Amount exceeds the max limit of ${self.MAX_DEPOSIT_AMOUNT}."
        return "No user logged in."

    def withdraw(self, amount):
        if isinstance(self.current_user, User):
            entered_pin = simpledialog.askstring("Withdrawal", "Enter your PIN:", show="*")
            if entered_pin == self.current_user.pin:
                if amount <= self.current_user.balance:
                    self.current_user.balance -= amount
                    self.current_user.transactions.append(f"Withdrew ${amount}")
                    self.save_users()
                    return f"Withdrew ${amount}. New balance: ${self.current_user.balance}"
                return "Insufficient funds."
            return "Incorrect PIN."
        return "No user logged in."

    def get_transactions(self):
        if isinstance(self.current_user, User):
            return self.current_user.transactions
        return []

class ATMGUI:
    def __init__(self, master):
        self.master = master
        self.master.title("My Bank ATM")

        self.atm = ATM()

        tk.Label(master, text="Username:").pack()
        self.username_entry = tk.Entry(master)
        self.username_entry.pack()

        tk.Label(master, text="Password:").pack()
        self.password_entry = tk.Entry(master, show="*")
        self.password_entry.pack()

        tk.Label(master, text="PIN:").pack()
        self.pin_entry = tk.Entry(master, show="*")
        self.pin_entry.pack()

        tk.Button(master, text="Login", command=self.login).pack()
        tk.Button(master, text="Create Account", command=self.create_account).pack()

        self.balance_var = tk.StringVar()
        self.balance_var.set("Login to view balance")
        tk.Label(master, textvariable=self.balance_var).pack()

        tk.Button(master, text="Deposit", command=self.deposit).pack()
        tk.Button(master, text="Withdraw", command=self.withdraw).pack()
        tk.Button(master, text="View Transactions", command=self.view_transactions).pack()
        tk.Button(master, text="Change PIN", command=self.change_pin).pack()

        tk.Label(master, text="Rate our bank:").pack()
        self.rating_var = tk.StringVar()
        self.rating_combobox = ttk.Combobox(master, textvariable=self.rating_var, values=[1, 2, 3, 4, 5])
        self.rating_combobox.pack()
        tk.Button(master, text="Submit Rating", command=self.submit_rating).pack()

        tk.Button(master, text="Exit", command=master.quit).pack()

    def create_account(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        pin = self.pin_entry.get()

        if not (username and password and pin):
            messagebox.showerror("Error", "All fields are required.")
            return

        result = self.atm.create_account(username, password, pin)
        messagebox.showinfo("Account", result)

    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        pin = self.pin_entry.get()

        result = self.atm.login(username, password, pin)
        messagebox.showinfo("Login", result)
        if "logged in" in result:
            self.update_balance()

    def deposit(self):
        if self.atm.current_user:
            amount = simpledialog.askfloat("Deposit", "Enter amount:")
            if amount is not None:
                result = self.atm.deposit(amount)
                messagebox.showinfo("Deposit", result)
                self.update_balance()
        else:
            messagebox.showwarning("Login Required", "Please login first.")

    def withdraw(self):
        if self.atm.current_user:
            amount = simpledialog.askfloat("Withdraw", "Enter amount:")
            if amount is not None:
                result = self.atm.withdraw(amount)
                messagebox.showinfo("Withdraw", result)
                self.update_balance()
        else:
            messagebox.showwarning("Login Required", "Please login first.")

    def view_transactions(self):
        if self.atm.current_user:
            transactions = self.atm.get_transactions()
            if transactions:
                messagebox.showinfo("Transactions", "\n".join(transactions))
            else:
                messagebox.showinfo("Transactions", "No transactions found.")
        else:
            messagebox.showwarning("Login Required", "Please login first.")

    def change_pin(self):
        if self.atm.current_user:
            current_pin = simpledialog.askstring("Change PIN", "Enter current PIN:", show="*")
            if current_pin == self.atm.current_user.pin:
                new_pin = simpledialog.askstring("Change PIN", "Enter new PIN:", show="*")
                if new_pin:
                    self.atm.current_user.pin = new_pin
                    self.atm.save_users()
                    messagebox.showinfo("Success", "PIN changed.")
                else:
                    messagebox.showinfo("Canceled", "PIN change canceled.")
            else:
                messagebox.showerror("Error", "Incorrect current PIN.")
        else:
            messagebox.showwarning("Login Required", "Please login first.")

    def submit_rating(self):
        if self.atm.current_user:
            rating = self.rating_var.get()
            if rating:
                messagebox.showinfo("Thanks", f"Thanks for rating us {rating} stars!")
            else:
                messagebox.showwarning("No Rating", "Please select a rating.")
        else:
            messagebox.showwarning("Login Required", "Please login first.")

    def update_balance(self):
        if self.atm.current_user:
            self.balance_var.set(f"Balance: ${self.atm.current_user.balance}")

def main():
    root = tk.Tk()
    app = ATMGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
