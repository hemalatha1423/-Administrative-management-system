import mysql.connector as mycon
import tkinter as tk
from tkinter import messagebox, simpledialog

# Establish MySQL connection
con = mycon.connect(host='localhost', user='root', password='user', database='project1')
cur = con.cursor()

# Function to add a resource
def add_resource():
    name = simpledialog.askstring("Add Resource", "Enter Resource Name:")
    category = simpledialog.askstring("Add Resource", "Enter Category:")
    total_quantity = simpledialog.askinteger("Add Resource", "Enter Total Quantity:")

    if name and category and total_quantity:
        cur.execute("INSERT INTO Resources (name, category, total_quantity, available_quantity) VALUES (%s, %s, %s, %s)",
                    (name, category, total_quantity, total_quantity))
        con.commit()
        messagebox.showinfo("Success", "Resource Added Successfully!")
    else:
        messagebox.showerror("Error", "All fields are required!")

# Function to log resource usage
def log_usage():
    resource_id = simpledialog.askinteger("Log Usage", "Enter Resource ID:")
    department_id = simpledialog.askinteger("Log Usage", "Enter Department ID:")
    usage_date = simpledialog.askstring("Log Usage", "Enter Usage Date (YYYY-MM-DD):")
    quantity_used = simpledialog.askinteger("Log Usage", "Enter Quantity Used:")

    cur.execute("SELECT available_quantity FROM Resources WHERE resource_id = %s", (resource_id,))
    available = cur.fetchone()

    if available and available[0] >= quantity_used:
        cur.execute("INSERT INTO BookingLogs (resource_id, department_id, usage_date, quantity_used) VALUES (%s, %s, %s, %s)",
                    (resource_id, department_id, usage_date, quantity_used))
        cur.execute("UPDATE Resources SET available_quantity = available_quantity - %s WHERE resource_id = %s",
                    (quantity_used, resource_id))
        con.commit()
        messagebox.showinfo("Success", "Resource Usage Logged!")
    else:
        messagebox.showerror("Error", "Not enough resources available!")

# Function to display all resources
def display_resources():
    cur.execute("SELECT * FROM Resources")
    records = cur.fetchall()
    resource_list.delete(0, tk.END)
    for row in records:
        resource_list.insert(tk.END, f"ID: {row[0]}, Name: {row[1]}, Available: {row[4]}")
    messagebox.showinfo("Success", "Resources Loaded!")

# Function to predict high-demand resources
def predict_demand():
    period = simpledialog.askstring("Predict Demand", "Enter Period (YYYY-MM):")
    cur.execute("""
        SELECT r.name, SUM(b.quantity_used) AS total_usage 
        FROM BookingLogs b
        JOIN Resources r ON b.resource_id = r.resource_id
        WHERE DATE_FORMAT(b.usage_date, '%Y-%m') = %s
        GROUP BY b.resource_id
        ORDER BY total_usage DESC
        LIMIT 5
    """, (period,))

    results = cur.fetchall()
    demand_list.delete(0, tk.END)
    for row in results:
        demand_list.insert(tk.END, f"Resource: {row[0]}, Usage: {row[1]}")
    messagebox.showinfo("Success", "High Demand Resources Predicted!")

# Function to suggest optimal resource allocation
def suggest_allocation():
    department_id = simpledialog.askinteger("Suggest Allocation", "Enter Department ID:")
    cur.execute("""
        SELECT r.resource_id, r.name, r.available_quantity 
        FROM Resources r
        WHERE r.available_quantity > (r.total_quantity * 0.5)  
        ORDER BY r.available_quantity DESC
        LIMIT 5
    """)

    results = cur.fetchall()
    allocation_list.delete(0, tk.END)
    for row in results:
        allocation_list.insert(tk.END, f"Resource: {row[1]}, Available: {row[2]}")
    messagebox.showinfo("Success", "Suggested Resource Allocations Displayed!")

# Create GUI window
root = tk.Tk()
root.title("Resource Optimization Engine")
root.geometry("500x600")

# Buttons for actions
tk.Label(root, text="Resource Optimization Engine", font=("Arial", 14, "bold")).pack(pady=10)
tk.Button(root, text="1. Add Resource", command=add_resource, width=25).pack(pady=5)
tk.Button(root, text="2. Log Resource Usage", command=log_usage, width=25).pack(pady=5)
tk.Button(root, text="3. Display Resources", command=display_resources, width=25).pack(pady=5)
tk.Button(root, text="4. Predict Resource Demand", command=predict_demand, width=25).pack(pady=5)
tk.Button(root, text="5. Suggest Resource Allocation", command=suggest_allocation, width=25).pack(pady=5)
tk.Button(root, text="0. Exit", command=root.quit, width=25, bg="red", fg="white").pack(pady=10)

# Lists to show results
tk.Label(root, text="Available Resources:").pack()
resource_list = tk.Listbox(root, width=50, height=5)
resource_list.pack()

tk.Label(root, text="High-Demand Resources:").pack()
demand_list = tk.Listbox(root, width=50, height=5)
demand_list.pack()

tk.Label(root, text="Suggested Allocations:").pack()
allocation_list = tk.Listbox(root, width=50, height=5)
allocation_list.pack()

# Start GUI
root.mainloop()
