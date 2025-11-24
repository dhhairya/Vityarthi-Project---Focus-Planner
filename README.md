# Vityarthi-Project
🎯 The Focus Planner: A Tkinter-Based Study Productivity Tool
Overview
The Focus Planner is a desktop application built using Python's Tkinter library designed to help students and professionals manage their study time, track productivity, and maintain focus.
It integrates essential productivity tools—a Stopwatch for active tracking, a Pomodoro Timer for structured work, a Daily Task Manager, and a robust Analytics dashboard—all within a single,
distraction-free environment.
This project demonstrates proficiency in GUI development, data persistence (JSON handling), and basic data visualization using the Canvas widget.

✨ Features
The application is organized into six main modules, accessible via a notebook (tabbed) interface:
1. Focus Area (Timers):
  Stopwatch: Track time spent on specific subjects, with automatic logging and saving of sessions (must be > 60 seconds).
  Pomodoro Timer: Implements a customizable Pomodoro technique (25/5 or 60/15 minutes) with automatic transition between focus and break sessions.
  Time spent in focus sessions is automatically logged to analytics.
2. Tasks: A simple, persistent daily to-do list with the ability to mark tasks as complete (✓). Includes a Progress Bar to visualize daily completion percentage.
3. Timetable: Manage weekly study schedules. Entries are stored and displayed, sorted by day and time.
4. Projects: Includes a customizable D-Day Countdown to track a major exam or deadline, along with a list for tracking other long-term projects.
5. Daily Diary: A space to log daily reflections, achievements, and goals. Saving an entry automatically triggers the calculation and update of the Focus Streak.
6. Analytics: Visualizes daily study distribution using a Bar Chart drawn on a Tkinter Canvas. Calculates and displays the user's Focus Level based on total historical study hours.
7. UX & Theming: Features a Dark Mode toggle for comfortable use in different lighting conditions.

⚙️ Technologies Used
Language: Python 3.x
GUI Framework: tkinter (Standard Python library)
Data Persistence: json (Used to save all tasks, diary entries, and study stats to planner_data.json)
Dependencies: None (Uses only standard library modules)

🚀 Installation and Setup
Since this project uses only the standard Python library (tkinter, json, os, time, datetime), no extra installation steps are required beyond having Python 3.x installed.

1. Clone the Repository
git clone [https://github.com/dhhairya/Vityarthi-Project---Focus-Planner.git]
cd focus-planner

2. Run the Application
Execute the main Python file directly:
python focus_planner.py

-> The application will launch in a new desktop window. All user data will be saved automatically in the same directory as planner_data.json.

🧪 Instructions for Testing
To verify the core functionalities, test the following scenarios:

Module : Stopwatch
Test Case : Start a session, let it run for >60 seconds, then "Stop & Save".
Expected Result : The elapsed time is logged to the daily analytics data.

Module : Pomodoro
Test Case : Start a 25-minute Pomodoro session.
Expected Result : The timer counts down. Upon reaching 00:00, a break session automatically starts.

Module : Tasks
Test Case : Add a new task, then double-click it.
Expected Result : A checkmark (✓) appears, and the Progress Bar updates instantly.

Module : Daily Diary
Test Case : Enter text and click "Save Daily Entry."
Expected Result : The "Streak" counter on the top header updates or resets based on the last recorded diary date.

Module : Analytics
Test Case : Run multiple stopwatch sessions for different subjects (e.g., "Math" and "Physics").
Expected Result : The bar chart displays two bars, proportional to the time spent on each subject.

Module : Theming
Test Case : Click the "Switch to Dark Mode" button.
Expected Result : The entire application UI successfully switches to the dark theme color scheme.

💡 Future Enhancements
--> Advanced Analytics: Introduce week-over-week comparison charts and a rolling 7-day average of focus time.
--> Notifications: Implement desktop notifications to alert the user when a Pomodoro break is over or a deadline is approaching.
--> Database Integration: Replace JSON persistence with a lightweight database (like SQLite) for better performance with large data sets.
--> Export Functionality: Allow users to export their study logs and daily diary entries as CSV or PDF files.



