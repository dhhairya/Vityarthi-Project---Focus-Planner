import tkinter as tk
from tkinter import ttk, messagebox
import datetime
import time
import json
import os
import random

# Attempt to import winsound for sound notifications (Windows only)
try:
    import winsound
    HAS_WINSOUND = True
except ImportError:
    HAS_WINSOUND = False
    
# File where all data will be saved
DATA_FILE = "planner_data.json"

# --- COLOR PALETTES ---
LIGHT_COLORS = {
    "bg": "#f4f6f9",          
    "card_bg": "#ffffff",     
    "primary": "#5e60ce",     
    "secondary": "#48cae4",   
    "success": "#2a9d8f",     
    "danger": "#e63946",      
    "warning": "#ffb703",     
    "text": "#333333",        
    "text_light": "#6c757d",  
    "timer_text": "#e63946",  
    "pomodoro": "#ff6b6b",    
    "chart_bar": "#4cc9f0",   
    "axis": "#aaaaaa"         
}

DARK_COLORS = {
    "bg": "#1e293b",          # Dark slate background
    "card_bg": "#0f172a",     # Very dark card background
    "primary": "#818cf8",     # Lighter purple/blue
    "secondary": "#38bdf8",   # Bright light blue
    "success": "#34d399",     # Bright green
    "danger": "#f87171",      # Lighter red
    "warning": "#fbbf24",     # Amber
    "text": "#f1f5f9",        # Off-white text
    "text_light": "#94a3b8",  # Grey text
    "timer_text": "#f87171",  # Lighter red for timer
    "pomodoro": "#f97316",    # Bright orange for Pomodoro
    "chart_bar": "#6366f1",   # Indigo for chart bars
    "axis": "#475569"         # Darker grey for axis
}

# Global COLORS dictionary will be set at initialization
COLORS = LIGHT_COLORS 

FONTS = {
    "header": ("Helvetica", 16, "bold"),
    "subheader": ("Helvetica", 12, "bold"),
    "body": ("Helvetica", 11),
    "input": ("Helvetica", 11, "bold"),
    "timer": ("Helvetica", 40, "bold"), 
    "small": ("Helvetica", 9)
}

MOTIVATIONAL_QUOTES = [
    "The best way to predict the future is to create it.",
    "The journey of a thousand miles begins with a single step.",
    "Strive for progress, not perfection.",
    "Don't watch the clock; do what it does. Keep going.",
    "Discipline is just choosing between what you want now and what you want most.",
    "Success is the sum of small efforts repeated day in and day out.",
    "You don't have to be great to start, but you have to start to be great."
]

class FocusPlannerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Focus Planner (YPT Style)")
        self.root.geometry("950x800")
        
        # Initialize theme preference
        self.current_theme = "light"
        global COLORS
        COLORS = LIGHT_COLORS
        
        # Load existing data
        self.data = self.load_data()

        # --- TIMER VARIABLES ---
        self.sw_running = False
        self.sw_start_time = 0
        self.sw_elapsed = 0
        self.pomo_running = False
        self.pomo_time_left = 25 * 60 
        self.pomo_mode = "Work" 
        self.pomo_duration_type = 25 

        # --- STYLE CONFIGURATION ---
        self.style = ttk.Style()
        self.update_styles()
        
        # Main Notebook (Tabs)
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(expand=True, fill='both', padx=15, pady=15)
        
        # --- Theme Toggle Button (Before tabs for easy access) ---
        self.theme_btn = ttk.Button(root, text="🌙 Toggle Dark Mode", command=self.toggle_theme, style="Primary.TButton")
        self.theme_btn.pack(side=tk.TOP, anchor="ne", padx=20, pady=5)
        
        # --- TAB 1: TIMETABLE ---
        self.tab_timetable = ttk.Frame(self.notebook, style="TFrame")
        self.notebook.add(self.tab_timetable, text=" 📅 Schedule ")
        self.setup_timetable_tab()

        # --- TAB 2: TASKS ---
        self.tab_tasks = ttk.Frame(self.notebook, style="TFrame")
        self.notebook.add(self.tab_tasks, text=" ✅ Tasks ")
        self.setup_tasks_tab()

        # --- TAB 3: PROJECTS ---
        self.tab_projects = ttk.Frame(self.notebook, style="TFrame")
        self.notebook.add(self.tab_projects, text=" 📚 Projects ")
        self.setup_projects_tab()

        # --- TAB 4: FOCUS AREA ---
        self.tab_focus = ttk.Frame(self.notebook, style="TFrame")
        self.notebook.add(self.tab_focus, text=" 🎯 Focus Area ")
        self.setup_focus_area_tab()

        # --- TAB 5: DAILY DIARY ---
        self.tab_diary = ttk.Frame(self.notebook, style="TFrame")
        self.notebook.add(self.tab_diary, text=" ✍️ Daily Diary ")
        self.setup_diary_tab()
        
        # Reapply styles to new widgets (initial setup complete)
        self.update_styles()

    def update_styles(self):
        # Must reset colors here since they change based on self.current_theme
        self.root.configure(bg=COLORS["bg"])
        self.style.theme_use('clam') 
        
        self.style.configure("TFrame", background=COLORS["bg"])
        self.style.configure("Card.TFrame", background=COLORS["card_bg"], relief="flat")
        self.style.configure("TLabel", background=COLORS["bg"], foreground=COLORS["text"], font=FONTS["body"])
        self.style.configure("Card.TLabel", background=COLORS["card_bg"], foreground=COLORS["text"], font=FONTS["body"])
        self.style.configure("Header.TLabel", font=FONTS["header"], foreground=COLORS["primary"], background=COLORS["card_bg"])
        self.style.configure("TEntry", fieldbackground=COLORS["bg"] if self.current_theme == "dark" else "white", 
                             foreground=COLORS["text"], insertbackground=COLORS["text"], borderwidth=1, relief="flat")
        
        # Treeview (Table) Styles
        tree_bg = COLORS["card_bg"] if self.current_theme == "light" else "#1f2937" # Slightly lighter than card_bg
        self.style.configure("Treeview", font=FONTS["body"], rowheight=25, background=tree_bg, fieldbackground=tree_bg, foreground=COLORS["text"])
        self.style.configure("Treeview.Heading", font=FONTS["subheader"], background="#475569" if self.current_theme == "dark" else "#e0e0e0", foreground=COLORS["text"])

        # Button Styles
        self.style.configure("TButton", font=FONTS["body"], borderwidth=0, focuscolor="none")
        self.style.map("TButton", background=[("active", COLORS["secondary"])])
        
        self.style.configure("Success.TButton", background=COLORS["success"], foreground=COLORS["card_bg"])
        self.style.configure("Danger.TButton", background=COLORS["danger"], foreground=COLORS["card_bg"])
        self.style.configure("Primary.TButton", background=COLORS["primary"], foreground=COLORS["card_bg"])
        self.style.configure("Warning.TButton", background=COLORS["warning"], foreground=COLORS["text"])
        self.style.configure("Pomodoro.TButton", background=COLORS["pomodoro"], foreground=COLORS["card_bg"])

    def toggle_theme(self):
        global COLORS
        if self.current_theme == "light":
            COLORS = DARK_COLORS
            self.current_theme = "dark"
            self.theme_btn.config(text="☀️ Toggle Light Mode")
        else:
            COLORS = LIGHT_COLORS
            self.current_theme = "light"
            self.theme_btn.config(text="🌙 Toggle Dark Mode")
        
        self.update_styles()
        self.root.update() # Force redraw of all widgets

        # Manually update non-ttk widgets (Labels, Text, Listbox, Canvas)
        for widget in self.root.winfo_descendants():
            try:
                if isinstance(widget, (tk.Label, tk.Canvas)):
                    widget.config(bg=COLORS["card_bg"])
                elif isinstance(widget, tk.Listbox):
                    widget.config(bg=COLORS["card_bg"], fg=COLORS["text"])
                elif isinstance(widget, tk.Text):
                    widget.config(bg=COLORS["card_bg"], fg=COLORS["text"], insertbackground=COLORS["text"])
                    
                # Specific updates for timer labels
                if hasattr(self, 'sw_label') and widget == self.sw_label:
                     self.sw_label.config(bg=COLORS["card_bg"], fg=COLORS["timer_text"])
                if hasattr(self, 'pomo_label') and widget == self.pomo_label:
                    color = COLORS["success"] if self.pomo_mode == "Break" else COLORS["pomodoro"]
                    self.pomo_label.config(bg=COLORS["card_bg"], fg=color)
                if hasattr(self, 'streak_label') and widget == self.streak_label:
                    self.streak_label.config(bg=COLORS["card_bg"], fg=COLORS["warning"])

            except tk.TclError:
                pass # Ignore widgets that don't have bg/fg properties

        if hasattr(self, 'canvas'): self.refresh_analytics() # Redraw graph lines

    def load_data(self):
        default_data = {
            "timetable_list": [], 
            "tasks": [],
            "projects": [],
            "diary_entries": {}, 
            "streak": 0,
            "last_diary_date": "",
            "study_stats": {},
            "exam_date": "" # New key for D-Day countdown
        }
        if not os.path.exists(DATA_FILE):
            return default_data
        try:
            with open(DATA_FILE, "r") as file:
                data = json.load(file)
                # Ensure all new keys exist for robustness
                data.setdefault("timetable_list", [])
                data.setdefault("study_stats", {})
                data.setdefault("exam_date", "")
                return data
        except:
            return default_data

    def save_data(self):
        with open(DATA_FILE, "w") as file:
            json.dump(self.data, file, indent=4)

    # ------------------ TAB 1: TIMETABLE (INTERACTIVE) ------------------
    def setup_timetable_tab(self):
        card = ttk.Frame(self.tab_timetable, style="Card.TFrame", padding=20)
        card.pack(expand=True, fill="both", padx=20, pady=20)
        
        ttk.Label(card, text="Weekly Schedule Manager", style="Header.TLabel").pack(pady=(0, 15))

        # Input Area - Using Grid for layout
        input_frame = ttk.Frame(card, style="Card.TFrame")
        input_frame.pack(fill="x", pady=10)

        # 1. Day Selection
        ttk.Label(input_frame, text="Day:", style="Card.TLabel").grid(row=0, column=0, sticky="w", padx=5)
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        self.tt_day_var = tk.StringVar()
        self.tt_day_cb = ttk.Combobox(input_frame, textvariable=self.tt_day_var, values=days, width=10, font=FONTS["body"], state="readonly")
        self.tt_day_cb.set("Monday")
        self.tt_day_cb.grid(row=1, column=0, padx=5, sticky="ew")

        # Time Helpers
        hours = [str(i).zfill(2) for i in range(1, 13)]
        mins = [str(i).zfill(2) for i in range(0, 60, 5)] 
        periods = ["AM", "PM"]

        # 2. Start Time Dropdowns
        ttk.Label(input_frame, text="From:", style="Card.TLabel").grid(row=0, column=1, sticky="w", padx=5)
        start_frame = ttk.Frame(input_frame, style="Card.TFrame")
        start_frame.grid(row=1, column=1, padx=5)

        self.start_h = ttk.Combobox(start_frame, values=hours, width=3, state="readonly", font=FONTS["body"])
        self.start_h.set("09")
        self.start_h.pack(side=tk.LEFT)
        ttk.Label(start_frame, text=":", style="Card.TLabel").pack(side=tk.LEFT)
        self.start_m = ttk.Combobox(start_frame, values=mins, width=3, state="readonly", font=FONTS["body"])
        self.start_m.set("00")
        self.start_m.pack(side=tk.LEFT)
        self.start_p = ttk.Combobox(start_frame, values=periods, width=4, state="readonly", font=FONTS["body"])
        self.start_p.set("AM")
        self.start_p.pack(side=tk.LEFT)

        # 3. End Time Dropdowns
        ttk.Label(input_frame, text="To:", style="Card.TLabel").grid(row=0, column=2, sticky="w", padx=5)
        end_frame = ttk.Frame(input_frame, style="Card.TFrame")
        end_frame.grid(row=1, column=2, padx=5)

        self.end_h = ttk.Combobox(end_frame, values=hours, width=3, state="readonly", font=FONTS["body"])
        self.end_h.set("10")
        self.end_h.pack(side=tk.LEFT)
        ttk.Label(end_frame, text=":", style="Card.TLabel").pack(side=tk.LEFT)
        self.end_m = ttk.Combobox(end_frame, values=mins, width=3, state="readonly", font=FONTS["body"])
        self.end_m.set("00")
        self.end_m.pack(side=tk.LEFT)
        self.end_p = ttk.Combobox(end_frame, values=periods, width=4, state="readonly", font=FONTS["body"])
        self.end_p.set("AM")
        self.end_p.pack(side=tk.LEFT)

        # 4. Subject Entry
        ttk.Label(input_frame, text="Subject/Task:", style="Card.TLabel").grid(row=0, column=3, sticky="w", padx=5)
        self.tt_subj_entry = ttk.Entry(input_frame, width=25, font=FONTS["input"])
        self.tt_subj_entry.grid(row=1, column=3, padx=5, sticky="ew")

        # 5. Add Button
        ttk.Button(input_frame, text="➕ Add", command=self.add_timetable_entry, style="Success.TButton").grid(row=1, column=4, padx=10, pady=10)

        # Treeview for Display
        columns = ("day", "time", "subject")
        self.tt_tree = ttk.Treeview(card, columns=columns, show="headings", height=15)
        self.tt_tree.heading("day", text="Day")
        self.tt_tree.heading("time", text="Time Slot")
        self.tt_tree.heading("subject", text="Subject / Activity")
        
        self.tt_tree.column("day", width=100)
        self.tt_tree.column("time", width=180)
        self.tt_tree.column("subject", width=300)
        
        self.tt_tree.pack(expand=True, fill="both", pady=10)

        # Remove Button
        ttk.Button(card, text="🗑 Remove Selected", command=self.remove_timetable_entry, style="Danger.TButton").pack(anchor="e")

        self.refresh_timetable()

    def add_timetable_entry(self):
        day = self.tt_day_var.get()
        subj = self.tt_subj_entry.get().strip()

        # Construct time string from dropdowns
        start_t = f"{self.start_h.get()}:{self.start_m.get()} {self.start_p.get()}"
        end_t = f"{self.end_h.get()}:{self.end_m.get()} {self.end_p.get()}"
        full_time_str = f"{start_t} - {end_t}"

        if subj:
            entry = {"day": day, "time": full_time_str, "subject": subj}
            self.data["timetable_list"].append(entry)
            
            # Sort by day
            day_order = {"Monday":1, "Tuesday":2, "Wednesday":3, "Thursday":4, "Friday":5, "Saturday":6, "Sunday":7}
            self.data["timetable_list"].sort(key=lambda x: day_order.get(x["day"], 8))
            
            self.save_data()
            self.tt_subj_entry.delete(0, tk.END)
            self.refresh_timetable()

    def remove_timetable_entry(self):
        selected = self.tt_tree.selection()
        if selected:
            item = self.tt_tree.item(selected[0])
            vals = item['values'] 
            
            for i, entry in enumerate(self.data["timetable_list"]):
                if entry["day"] == vals[0] and str(entry["time"]) == str(vals[1]) and entry["subject"] == vals[2]:
                    del self.data["timetable_list"][i]
                    break
            
            self.save_data()
            self.refresh_timetable()

    def refresh_timetable(self):
        for item in self.tt_tree.get_children():
            self.tt_tree.delete(item)
        for entry in self.data["timetable_list"]:
            self.tt_tree.insert("", tk.END, values=(entry["day"], entry["time"], entry["subject"]))

    # ------------------ TAB 2: TASKS (INTERACTIVE) ------------------
    def setup_tasks_tab(self):
        card = ttk.Frame(self.tab_tasks, style="Card.TFrame", padding=20)
        card.pack(expand=True, fill="both", padx=20, pady=20)
        ttk.Label(card, text="Daily Goals & To-Do", style="Header.TLabel").pack(pady=(0, 15))

        # Progress Bar for Tasks (New Feature)
        self.task_progress_var = tk.DoubleVar()
        self.task_progress_bar = ttk.Progressbar(card, orient="horizontal", length=300, mode="determinate", variable=self.task_progress_var, style="TProgressbar")
        self.task_progress_bar.pack(fill="x", pady=5)
        
        self.task_progress_lbl = ttk.Label(card, text="0% Complete", style="Card.TLabel")
        self.task_progress_lbl.pack(pady=(0, 10))
        
        input_frame = ttk.Frame(card, style="Card.TFrame")
        input_frame.pack(fill="x", pady=10)
        self.task_entry = ttk.Entry(input_frame, font=FONTS["input"], width=40)
        self.task_entry.pack(side=tk.LEFT, fill="x", expand=True, padx=(0, 10))
        ttk.Button(input_frame, text="➕ Add Task", command=self.add_task, style="Success.TButton").pack(side=tk.LEFT)

        # Using Listbox for tasks
        list_frame = ttk.Frame(card, style="Card.TFrame")
        list_frame.pack(expand=True, fill="both", pady=10)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill="y")
        
        self.tasks_listbox = tk.Listbox(list_frame, width=60, height=15, font=FONTS["input"], 
                                        bg=COLORS["card_bg"], fg=COLORS["text"], relief="flat", highlightthickness=0,
                                        yscrollcommand=scrollbar.set, selectmode=tk.SINGLE)
        self.tasks_listbox.pack(side=tk.LEFT, expand=True, fill="both")
        scrollbar.config(command=self.tasks_listbox.yview)

        # Action Buttons
        btn_frame = ttk.Frame(card, style="Card.TFrame")
        btn_frame.pack(fill="x", pady=5)
        
        ttk.Button(btn_frame, text="✅ Mark as Done", command=self.mark_task_done, style="Primary.TButton").pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🗑 Remove", command=self.delete_task, style="Danger.TButton").pack(side=tk.RIGHT, padx=5)
        
        self.refresh_tasks_list()

    def add_task(self):
        if t := self.task_entry.get().strip():
            self.data["tasks"].insert(0, t) 
            self.save_data()
            self.task_entry.delete(0, tk.END)
            self.refresh_tasks_list()

    def mark_task_done(self):
        try:
            index = self.tasks_listbox.curselection()[0]
            task_text = self.data["tasks"][index]
            
            if not task_text.startswith("✓"):
                # Remove old, add marked version to bottom
                del self.data["tasks"][index]
                self.data["tasks"].append(f"✓ {task_text}")
                self.save_data()
                self.refresh_tasks_list()
        except IndexError:
            messagebox.showwarning("Selection", "Please select a task to mark as done.")

    def delete_task(self):
        try:
            del self.data["tasks"][self.tasks_listbox.curselection()[0]]
            self.save_data()
            self.refresh_tasks_list()
        except IndexError: pass

    def refresh_tasks_list(self):
        self.tasks_listbox.delete(0, tk.END)
        completed_count = 0
        total_count = len(self.data["tasks"])
        
        for t in self.data["tasks"]:
            self.tasks_listbox.insert(tk.END, f" {t}")
            if t.startswith("✓"):
                completed_count += 1
                # Change color for completed tasks
                idx = self.tasks_listbox.size() - 1
                self.tasks_listbox.itemconfig(idx, fg=COLORS["success"])

        # Update Progress Bar (New Feature)
        percentage = (completed_count / total_count) * 100 if total_count > 0 else 0
        self.task_progress_var.set(percentage)
        self.task_progress_lbl.config(text=f"{completed_count}/{total_count} Tasks Complete ({percentage:.0f}%)")

    # ------------------ TAB 3: PROJECTS ------------------
    def setup_projects_tab(self):
        card = ttk.Frame(self.tab_projects, style="Card.TFrame", padding=20)
        card.pack(expand=True, fill="both", padx=20, pady=20)
        ttk.Label(card, text="Projects & Assignments", style="Header.TLabel").pack(pady=(0, 15))
        
        # D-Day Countdown (New Feature)
        d_day_frame = ttk.Frame(card, style="Card.TFrame")
        d_day_frame.pack(fill="x", pady=5)
        ttk.Label(d_day_frame, text="Major Exam Date (YYYY-MM-DD):", style="Card.TLabel").pack(side=tk.LEFT, padx=5)
        
        self.exam_date_entry = ttk.Entry(d_day_frame, font=FONTS["input"], width=15)
        self.exam_date_entry.insert(0, self.data["exam_date"] or "YYYY-MM-DD")
        self.exam_date_entry.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(d_day_frame, text="Set Date", command=self.set_exam_date, style="Warning.TButton").pack(side=tk.LEFT, padx=5)
        
        self.countdown_label = ttk.Label(card, text="", font=FONTS["subheader"], foreground=COLORS["danger"], style="Card.TLabel")
        self.countdown_label.pack(pady=10)
        self.update_countdown()

        # Project Input
        input_frame = ttk.Frame(card, style="Card.TFrame")
        input_frame.pack(fill="x", pady=5)
        
        self.proj_name_entry = ttk.Entry(input_frame, font=FONTS["input"], width=30)
        self.proj_name_entry.grid(row=0, column=0, padx=5, sticky="ew")
        self.proj_name_entry.insert(0, "Project Name")

        self.proj_date_entry = ttk.Entry(input_frame, font=FONTS["input"], width=15)
        self.proj_date_entry.grid(row=0, column=1, padx=5)
        self.proj_date_entry.insert(0, "Due Date")
        
        ttk.Button(input_frame, text="➕ Add Project", command=self.add_project, style="Success.TButton").grid(row=0, column=2, padx=5)
        
        self.projects_listbox = tk.Listbox(card, width=70, height=10, font=FONTS["input"], bg=COLORS["card_bg"], fg=COLORS["text"], relief="flat")
        self.projects_listbox.pack(expand=True, fill="both", pady=10)
        ttk.Button(card, text="✓ Complete / Remove", command=self.delete_project, style="Danger.TButton").pack(anchor="e")
        self.refresh_projects_list()

    def set_exam_date(self):
        date_str = self.exam_date_entry.get().strip()
        try:
            datetime.datetime.strptime(date_str, "%Y-%m-%d")
            self.data["exam_date"] = date_str
            self.save_data()
            self.update_countdown()
            messagebox.showinfo("Success", f"Exam date set to {date_str}")
        except ValueError:
            messagebox.showerror("Error", "Please enter the date in YYYY-MM-DD format.")

    def update_countdown(self):
        if not self.data["exam_date"]:
            self.countdown_label.config(text="Set a major exam date!")
            self.root.after(1000, self.update_countdown)
            return

        try:
            target_date = datetime.datetime.strptime(self.data["exam_date"], "%Y-%m-%d").date()
            today = datetime.date.today()
            
            if target_date > today:
                delta = (target_date - today).days
                self.countdown_label.config(text=f"🚨 D-{delta} Days until {self.data['exam_date']} 🚨", foreground=COLORS["danger"])
            elif target_date == today:
                self.countdown_label.config(text=f"🚨 D-DAY IS HERE! Good luck! 🚨", foreground=COLORS["success"])
            else:
                delta = (today - target_date).days
                self.countdown_label.config(text=f"{delta} days since {self.data['exam_date']}", foreground=COLORS["text_light"])
        except:
            self.countdown_label.config(text="Error calculating countdown.")
        
        self.root.after(1000 * 60, self.update_countdown) # Update every minute

    def add_project(self):
        if self.proj_name_entry.get() and self.proj_date_entry.get():
            self.data["projects"].append(f"{self.proj_name_entry.get()} | Due: {self.proj_date_entry.get()}")
            self.save_data()
            self.proj_name_entry.delete(0, tk.END)
            self.proj_date_entry.delete(0, tk.END)
            self.proj_name_entry.insert(0, "Project Name")
            self.proj_date_entry.insert(0, "Due Date")
            self.refresh_projects_list()

    def delete_project(self):
        try:
            del self.data["projects"][self.projects_listbox.curselection()[0]]
            self.save_data()
            self.refresh_projects_list()
        except: pass

    def refresh_projects_list(self):
        self.projects_listbox.delete(0, tk.END)
        for p in self.data["projects"]: self.projects_listbox.insert(tk.END, f" 📘 {p}")

    # ------------------ TAB 4: FOCUS AREA (STOPWATCH, POMODORO, ANALYTICS) ------------------
    def setup_focus_area_tab(self):
        self.sub_notebook = ttk.Notebook(self.tab_focus)
        self.sub_notebook.pack(expand=True, fill='both', padx=10, pady=10)
        
        self.quote_label = ttk.Label(self.tab_focus, text=f"💬 {random.choice(MOTIVATIONAL_QUOTES)}", font=FONTS["subheader"], foreground=COLORS["secondary"])
        self.quote_label.pack(pady=(0, 10))
        
        # 1. Stopwatch
        self.sub_stopwatch = ttk.Frame(self.sub_notebook, style="Card.TFrame")
        self.sub_notebook.add(self.sub_stopwatch, text=" ⏱ Stopwatch ")
        self.setup_stopwatch_ui()

        # 2. Pomodoro
        self.sub_pomodoro = ttk.Frame(self.sub_notebook, style="Card.TFrame")
        self.sub_notebook.add(self.sub_pomodoro, text=" 🍅 Pomodoro ")
        self.setup_pomodoro_ui()

        # 3. Analytics
        self.sub_analytics = ttk.Frame(self.sub_notebook, style="Card.TFrame")
        self.sub_notebook.add(self.sub_analytics, text=" 📊 Analytics ")
        self.setup_analytics_ui()
        
        self.sub_notebook.bind("<<NotebookTabChanged>>", self.on_focus_tab_change)

    # --- Feature 1: Stopwatch Logic (With Milliseconds) ---
    def setup_stopwatch_ui(self):
        frame = ttk.Frame(self.sub_stopwatch, style="Card.TFrame")
        frame.pack(expand=True, fill="both", padx=20, pady=20)

        # Gamification: Level Label (New Feature)
        self.level_lbl_sw = ttk.Label(frame, text=self.get_focus_level(), font=FONTS["subheader"], foreground=COLORS["warning"], style="Card.TLabel")
        self.level_lbl_sw.pack(pady=(0, 10))
        
        ttk.Label(frame, text="Subject:", style="Card.TLabel").pack()
        self.sw_subject = ttk.Entry(frame, font=FONTS["input"], justify="center")
        self.sw_subject.insert(0, "General Study")
        self.sw_subject.pack(pady=5)

        # Big Timer
        self.sw_label = tk.Label(frame, text="00:00:00.00", font=FONTS["timer"], bg=COLORS["card_bg"], fg=COLORS["timer_text"])
        self.sw_label.pack(pady=20)

        btn_frame = ttk.Frame(frame, style="Card.TFrame")
        btn_frame.pack(pady=10)
        self.btn_sw_start = ttk.Button(btn_frame, text="▶ Start", command=self.start_stopwatch, style="Success.TButton")
        self.btn_sw_start.pack(side=tk.LEFT, padx=10)
        self.btn_sw_stop = ttk.Button(btn_frame, text="⏹ Stop & Save", command=self.stop_stopwatch, style="Danger.TButton")
        self.btn_sw_stop.pack(side=tk.LEFT, padx=10)
        self.btn_sw_stop.state(['disabled'])
        
        ttk.Label(frame, text=f"Today Studied: {self.get_today_total_time()}", style="Card.TLabel").pack(pady=10)


    def start_stopwatch(self):
        if not self.sw_running:
            self.sw_running = True
            self.sw_start_time = time.time() - self.sw_elapsed
            self.btn_sw_start.config(state="disabled")
            self.btn_sw_stop.state(['!disabled'])
            self.update_stopwatch()

    def stop_stopwatch(self):
        if self.sw_running:
            self.sw_running = False
            self.btn_sw_start.config(state="normal")
            
            subject = self.sw_subject.get().strip() or "Unknown"
            duration = int(self.sw_elapsed)
            
            if duration > 0:
                self.log_study_session(subject, duration)
                messagebox.showinfo("Saved", f"Logged {self.format_time(duration)} for {subject}")
            else:
                messagebox.showinfo("Stopped", "Timer stopped with no measurable duration.")
            
            self.sw_elapsed = 0
            self.sw_label.config(text="00:00:00.00")
            self.level_lbl_sw.config(text=self.get_focus_level())
            self.btn_sw_stop.state(['disabled'])

    def update_stopwatch(self):
        if self.sw_running:
            self.sw_elapsed = time.time() - self.sw_start_time
            
            total_secs = int(self.sw_elapsed)
            mins, secs = divmod(total_secs, 60)
            hours, mins = divmod(mins, 60)
            ms = int((self.sw_elapsed - total_secs) * 100)
            
            time_str = f"{hours:02d}:{mins:02d}:{secs:02d}.{ms:02d}"
            self.sw_label.config(text=time_str)
            
            self.root.after(50, self.update_stopwatch)

    # --- Feature 2: Pomodoro Logic (With 60m option) ---
    def setup_pomodoro_ui(self):
        frame = ttk.Frame(self.sub_pomodoro, style="Card.TFrame")
        frame.pack(expand=True, fill="both", padx=20, pady=20)

        # Gamification: Level Label (New Feature)
        self.level_lbl_pomo = ttk.Label(frame, text=self.get_focus_level(), font=FONTS["subheader"], foreground=COLORS["warning"], style="Card.TLabel")
        self.level_lbl_pomo.pack(pady=(0, 10))
        
        self.pomo_status_lbl = ttk.Label(frame, text="Select Mode", style="Header.TLabel", foreground=COLORS["pomodoro"])
        self.pomo_status_lbl.pack(pady=10)

        self.pomo_label = tk.Label(frame, text="25:00", font=FONTS["timer"], bg=COLORS["card_bg"], fg=COLORS["pomodoro"])
        self.pomo_label.pack(pady=20)

        # Mode Selection
        mode_frame = ttk.Frame(frame, style="Card.TFrame")
        mode_frame.pack(pady=10)
        
        ttk.Button(mode_frame, text="25 min Focus", command=lambda: self.set_pomo_mode(25), style="Primary.TButton").pack(side=tk.LEFT, padx=5)
        ttk.Button(mode_frame, text="60 min Focus", command=lambda: self.set_pomo_mode(60), style="Warning.TButton").pack(side=tk.LEFT, padx=5)

        # Controls
        ctrl_frame = ttk.Frame(frame, style="Card.TFrame")
        ctrl_frame.pack(pady=20)
        self.btn_pomo_start = ttk.Button(ctrl_frame, text="▶ Start Focus", command=self.start_pomodoro, style="Pomodoro.TButton")
        self.btn_pomo_start.pack(side=tk.LEFT, padx=10)
        ttk.Button(ctrl_frame, text="🔄 Reset", command=self.reset_pomodoro, style="Primary.TButton").pack(side=tk.LEFT, padx=10)
        
        self.set_pomo_mode(25) # Default

    def set_pomo_mode(self, mins):
        if not self.pomo_running:
            self.pomo_duration_type = mins
            self.pomo_time_left = mins * 60
            self.pomo_mode = "Work"
            self.pomo_label.config(text=f"{mins:02d}:00", fg=COLORS["pomodoro"])
            self.pomo_status_lbl.config(text=f"{mins}m Focus Session", foreground=COLORS["pomodoro"])

    def start_pomodoro(self):
        if not self.pomo_running:
            self.pomo_running = True
            self.btn_pomo_start.config(state="disabled")
            self.run_pomodoro()

    def reset_pomodoro(self):
        self.pomo_running = False
        self.set_pomo_mode(self.pomo_duration_type)
        self.btn_pomo_start.config(state="normal", text="▶ Start Focus")

    def run_pomodoro(self):
        if self.pomo_running and self.pomo_time_left > 0:
            self.pomo_time_left -= 1
            mins, secs = divmod(self.pomo_time_left, 60)
            self.pomo_label.config(text=f"{mins:02d}:{secs:02d}")
            self.root.after(1000, self.run_pomodoro)
        elif self.pomo_running and self.pomo_time_left <= 0:
            self.pomo_running = False
            self.btn_pomo_start.config(state="normal")
            
            self.play_sound_notification() # Play sound

            if self.pomo_mode == "Work":
                self.log_study_session(f"Pomodoro ({self.pomo_duration_type}m)", self.pomo_duration_type * 60)
                messagebox.showinfo("Focus Complete", "Great job!")
                
                self.level_lbl_pomo.config(text=self.get_focus_level())
                
                # Determine break time
                break_time = 5 if self.pomo_duration_type == 25 else 10
                self.pomo_mode = "Break"
                self.pomo_time_left = break_time * 60
                
                self.pomo_status_lbl.config(text=f"Break Time ({break_time}m)", foreground=COLORS["success"])
                self.pomo_label.config(text=f"{break_time:02d}:00", fg=COLORS["success"])
                self.btn_pomo_start.config(text="▶ Start Break")
            else:
                messagebox.showinfo("Break Over", "Back to work!")
                self.reset_pomodoro()
    
    def play_sound_notification(self):
        if HAS_WINSOUND:
            # Simple Beep: Frequency (Hz), Duration (ms)
            winsound.Beep(440, 500) 
            winsound.Beep(660, 750) 
        # On other OS/environments, this would require platform-specific libraries or web audio API

    # --- Feature 3: Analytics Logic (Detailed Graph) ---
    def setup_analytics_ui(self):
        self.analytics_frame = ttk.Frame(self.sub_analytics, style="Card.TFrame")
        self.analytics_frame.pack(expand=True, fill="both", padx=20, pady=20)
        
        self.stats_label = ttk.Label(self.analytics_frame, text="Today's Study Stats", style="Header.TLabel")
        self.stats_label.pack(pady=10)

        # Canvas for detailed drawing
        self.canvas_w = 600
        self.canvas_h = 350
        self.canvas = tk.Canvas(self.analytics_frame, width=self.canvas_w, height=self.canvas_h, bg=COLORS["card_bg"], highlightthickness=0)
        self.canvas.pack(pady=10)
        
        self.stats_text = tk.Label(self.analytics_frame, text="Start studying to see stats!", 
                                   bg=COLORS["card_bg"], fg=COLORS["text"], font=FONTS["body"], justify="left")
        self.stats_text.pack(pady=10)

    def on_focus_tab_change(self, event):
        selected_tab = self.sub_notebook.select()
        tab_text = self.sub_notebook.tab(selected_tab, "text")
        if "Analytics" in tab_text:
            self.refresh_analytics()

    def refresh_analytics(self):
        self.canvas.delete("all")
        today_str = str(datetime.date.today())
        today_stats = self.data["study_stats"].get(today_str, {})
        
        self.canvas.config(bg=COLORS["card_bg"])

        if not today_stats:
            self.stats_text.config(text="No study records for today yet.", bg=COLORS["card_bg"], fg=COLORS["text"])
            return

        self.stats_text.config(text="", bg=COLORS["card_bg"], fg=COLORS["text"])
        
        # Dimensions
        c_w, c_h = self.canvas_w, self.canvas_h
        margin_left = 60
        margin_bottom = 50
        graph_w = c_w - margin_left - 20
        graph_h = c_h - margin_bottom - 30

        # Draw Axis Lines
        self.canvas.create_line(margin_left, c_h - margin_bottom, c_w - 20, c_h - margin_bottom, fill=COLORS["axis"], width=2) # X Axis
        self.canvas.create_line(margin_left, c_h - margin_bottom, margin_left, 30, fill=COLORS["axis"], width=2) # Y Axis

        # Calculate Max Scale
        max_seconds = max(today_stats.values()) if today_stats else 1
        max_mins = max_seconds / 60
        scale_max_mins = max(10, (int(max_mins / 10) + 1) * 10) # At least 10 mins, rounded up
        
        # Draw Y Axis Labels (Time)
        steps = 5
        for i in range(steps + 1):
            val_mins = (scale_max_mins / steps) * i
            y_pos = (c_h - margin_bottom) - (graph_h / steps) * i
            label = f"{int(val_mins)}m"
            self.canvas.create_text(margin_left - 10, y_pos, text=label, anchor="e", font=("Arial", 8), fill=COLORS["text_light"])
            self.canvas.create_line(margin_left - 5, y_pos, margin_left, y_pos, fill=COLORS["axis"])

        # Draw Bars (Enhanced with better color cycling)
        count = len(today_stats)
        bar_width = min(60, graph_w / (count * 2))
        spacing = graph_w / (count + 1)
        
        # Bar colors for variety (New Feature: Tagging System)
        bar_colors = ["#4cc9f0", "#4361ee", "#3a0ca3", "#7209b7", "#f72585", "#ffb703", "#2a9d8f", "#e63946"]
        idx = 0
        
        for subject, seconds in today_stats.items():
            mins = seconds / 60
            bar_height = (mins / scale_max_mins) * graph_h
            if bar_height < 2: bar_height = 2
            
            x_center = margin_left + (spacing * (idx + 1))
            x0 = x_center - bar_width / 2
            x1 = x_center + bar_width / 2
            y1 = c_h - margin_bottom
            y0 = y1 - bar_height
            
            color = bar_colors[idx % len(bar_colors)]
            
            # Bar
            self.canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline="")
            
            # Value Label (Top of bar)
            self.canvas.create_text(x_center, y0 - 10, text=f"{int(mins)}m", font=("Arial", 9, "bold"), fill=COLORS["text"])
            
            # X Axis Label (Subject)
            subj_name = subject[:8] + ".." if len(subject) > 8 else subject
            self.canvas.create_text(x_center, y1 + 15, text=subj_name, font=("Arial", 9, "bold"), fill=COLORS["text"])
            
            idx += 1

        # Summary Text
        total_secs = sum(today_stats.values())
        h, m = divmod(int(total_secs/60), 60)
        self.stats_text.config(text=f"Total: {h}h {m}m | Subjects: {count}")

    # --- SHARED HELPERS ---
    def get_total_study_seconds(self):
        total = 0
        for day_stats in self.data["study_stats"].values():
            total += sum(day_stats.values())
        return total

    def get_focus_level(self):
        total_seconds = self.get_total_study_seconds()
        total_hours = total_seconds / 3600
        
        if total_hours < 1:
            return "🐣 Novice Focus (0-1h)"
        elif total_hours < 10:
            return "📚 Student Rank (1-10h)"
        elif total_hours < 50:
            return "📈 Rising Scholar (10-50h)"
        elif total_hours < 100:
            return "🎓 Master Focused (50-100h)"
        else:
            return "👑 Grandmaster (100h+)"

    def get_today_total_time(self):
        today_str = str(datetime.date.today())
        today_stats = self.data["study_stats"].get(today_str, {})
        total_secs = sum(today_stats.values())
        h, m = divmod(int(total_secs/60), 60)
        return f"{h}h {m}m"

    def log_study_session(self, subject, seconds):
        today_str = str(datetime.date.today())
        
        # Diary
        time_str = self.format_time(seconds)
        new_entry = f"\n[Focus Log] Studied {subject} for {time_str}"
        current_diary = self.data["diary_entries"].get(today_str, "")
        self.data["diary_entries"][today_str] = current_diary + new_entry
        if hasattr(self, 'diary_text'):
            self.diary_text.insert(tk.END, new_entry)

        # Stats
        if today_str not in self.data["study_stats"]:
            self.data["study_stats"][today_str] = {}
        
        cur = self.data["study_stats"][today_str].get(subject, 0)
        self.data["study_stats"][today_str][subject] = cur + seconds

        self.save_data()

    def format_time(self, seconds):
        mins, secs = divmod(int(seconds), 60)
        hours, mins = divmod(mins, 60)
        return f"{hours:02d}h {mins:02d}m {secs:02d}s"

    # ------------------ TAB 5: DAILY DIARY ------------------
    def setup_diary_tab(self):
        card = ttk.Frame(self.tab_diary, style="Card.TFrame", padding=20)
        card.pack(expand=True, fill="both", padx=20, pady=20)
        self.streak_label = tk.Label(card, text=f"🔥 Streak: {self.data['streak']} Days", font=("Helvetica", 14, "bold"), fg=COLORS["warning"], bg=COLORS["card_bg"])
        self.streak_label.pack(pady=5)
        
        ttk.Label(card, text="Daily Journal & Logs", style="Card.TLabel").pack()

        self.diary_text = tk.Text(card, height=10, width=60, font=("Georgia", 11, "bold"), 
                                  bg=COLORS["card_bg"], fg=COLORS["text"], insertbackground=COLORS["text"], 
                                  relief="flat", bd=1, highlightthickness=1, highlightbackground=COLORS["axis"])
        self.diary_text.pack(expand=True, fill="both", pady=10)
        self.diary_text.insert("1.0", self.data["diary_entries"].get(str(datetime.date.today()), "Write your thoughts and daily plans here..."))
        
        ttk.Button(card, text="💾 Save Entry & Update Streak", command=self.save_diary, style="Primary.TButton").pack(fill="x", pady=5)

    def save_diary(self):
        content = self.diary_text.get("1.0", tk.END).strip()
        today = datetime.date.today()
        today_str = str(today)
        
        self.data["diary_entries"][today_str] = content
        
        # Streak Logic
        last = self.data.get("last_diary_date", "")
        if last and last != today_str:
            try:
                delta = (today - datetime.datetime.strptime(last, "%Y-%m-%d").date()).days
                if delta == 1: self.data["streak"] += 1
                else: self.data["streak"] = 1
            except ValueError:
                self.data["streak"] = 1 # Reset on invalid date format
        elif not last:
            self.data["streak"] = 1
            
        self.data["last_diary_date"] = today_str
        self.save_data()
        self.streak_label.config(text=f"🔥 Streak: {self.data['streak']} Days")
        messagebox.showinfo("Saved", "Diary Updated")

if __name__ == "__main__":
    root = tk.Tk()
    app = FocusPlannerApp(root)
    root.mainloop()