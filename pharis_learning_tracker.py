import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import threading
import time
import requests
from datetime import datetime, date, timedelta
import calendar

class PharisLearningTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("The Pharis Learning Track")
        self.root.geometry("1000x700")
        self.root.configure(bg='#1e3a5f')  # Navy blue
        
        # Color scheme
        self.colors = {
            'primary': '#1e3a5f',    # Navy blue
            'secondary': '#ff8c00',   # Orange
            'accent': '#32cd32',      # Green
            'light': '#ecf0f1',       # Light gray
            'dark': '#2c3e50'         # Dark gray
        }
        
        # Timer variables
        self.timer_running = False
        self.timer_paused = False
        self.session_start_time = None
        self.pause_start_time = None
        self.total_paused_time = 0
        self.current_session_time = 0
        
        # Data file path
        self.data_file = "learning_data.json"
        self.load_data()
        
        # Create main interface
        self.create_widgets()
        self.update_displays()
        self.update_timer_display()
        
    def load_data(self):
        """Load data from JSON file or create default structure"""
        try:
            with open(self.data_file, 'r') as f:
                data = json.load(f)
                self.learning_sessions = data.get('sessions', [])
                self.milestones = data.get('milestones', self.get_default_milestones())
                self.notes = data.get('notes', [])
                self.opportunities = data.get('opportunities', [])
                self.collaboration_notes = data.get('collaboration_notes', [])
        except FileNotFoundError:
            self.learning_sessions = []
            self.milestones = self.get_default_milestones()
            self.notes = []
            self.opportunities = []
            self.collaboration_notes = []
            self.save_data()
    
    def get_default_milestones(self):
        """Default skill-based milestones"""
        return [
            # Python Progression
            {"category": "Python", "skill": "Variables & Data Types", "status": "Not Started", "order": 1},
            {"category": "Python", "skill": "Functions & Control Flow", "status": "Not Started", "order": 2},
            {"category": "Python", "skill": "Classes & Objects", "status": "Not Started", "order": 3},
            {"category": "Python", "skill": "File Handling & Error Management", "status": "Not Started", "order": 4},
            {"category": "Python", "skill": "Libraries & Modules", "status": "Not Started", "order": 5},
            
            # Database Progression
            {"category": "Database", "skill": "Basic SQL Queries", "status": "Not Started", "order": 6},
            {"category": "Database", "skill": "Joins & Relationships", "status": "Not Started", "order": 7},
            {"category": "Database", "skill": "Database Design", "status": "Not Started", "order": 8},
            {"category": "Database", "skill": "Performance Optimization", "status": "Not Started", "order": 9},
            
            # API & Integration
            {"category": "Integration", "skill": "Read API Documentation", "status": "Not Started", "order": 10},
            {"category": "Integration", "skill": "Test APIs with Tools", "status": "Not Started", "order": 11},
            {"category": "Integration", "skill": "Handle API Errors", "status": "Not Started", "order": 12},
            {"category": "Integration", "skill": "Production Deployment", "status": "Not Started", "order": 13},
            
            # Business Applications
            {"category": "Business", "skill": "M-Pesa Integration", "status": "Not Started", "order": 14},
            {"category": "Business", "skill": "WhatsApp API", "status": "Not Started", "order": 15},
            {"category": "Business", "skill": "E-commerce Logic", "status": "Not Started", "order": 16},
            {"category": "Business", "skill": "Payment Security", "status": "Not Started", "order": 17}
        ]
    
    def save_data(self):
        """Save all data to JSON file"""
        data = {
            'sessions': self.learning_sessions,
            'milestones': self.milestones,
            'notes': self.notes,
            'opportunities': self.opportunities,
            'collaboration_notes': self.collaboration_notes
        }
        with open(self.data_file, 'w') as f:
            json.dump(data, f, indent=2, default=str)
    
    def create_widgets(self):
        """Create the main interface"""
        # Header with timer and current milestone
        self.create_header()
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Dashboard Tab (shows first)
        self.create_dashboard_tab()
        
        # Timer & Session Tab
        self.create_timer_tab()
        
        # Milestones Tab
        self.create_milestones_tab()
        
        # Progress Visualization Tab
        self.create_visualization_tab()
        
        # Opportunities Tab
        self.create_opportunities_tab()
        
        # Collaboration Tab
        self.create_collaboration_tab()
        
        # Notes Tab
        self.create_notes_tab()
    
    def create_header(self):
        """Create header with title, timer, and current milestone"""
        header_frame = tk.Frame(self.root, bg=self.colors['primary'], height=80)
        header_frame.pack(fill='x', padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        # Title
        title_label = tk.Label(header_frame, text="The Pharis Learning Track", 
                              font=('Arial', 20, 'bold'), fg=self.colors['light'], 
                              bg=self.colors['primary'])
        title_label.pack(side='left', padx=20, pady=20)
        
        # Timer display
        timer_frame = tk.Frame(header_frame, bg=self.colors['primary'])
        timer_frame.pack(side='right', padx=20, pady=15)
        
        tk.Label(timer_frame, text="Session Timer:", font=('Arial', 10), 
                fg=self.colors['light'], bg=self.colors['primary']).pack()
        
        self.timer_label = tk.Label(timer_frame, text="00:00:00", 
                                   font=('Arial', 16, 'bold'), 
                                   fg=self.colors['secondary'], bg=self.colors['primary'])
        self.timer_label.pack()
        
        # Current milestone
        milestone_frame = tk.Frame(header_frame, bg=self.colors['primary'])
        milestone_frame.pack(side='right', padx=20, pady=15)
        
        tk.Label(milestone_frame, text="Current Focus:", font=('Arial', 10), 
                fg=self.colors['light'], bg=self.colors['primary']).pack()
        
        self.current_milestone_label = tk.Label(milestone_frame, text="Getting Started", 
                                               font=('Arial', 12, 'bold'), 
                                               fg=self.colors['accent'], bg=self.colors['primary'])
        self.current_milestone_label.pack()
    
    def create_dashboard_tab(self):
        """Create main dashboard showing today's focus and quick stats"""
        dashboard_frame = ttk.Frame(self.notebook)
        self.notebook.add(dashboard_frame, text="Dashboard")
        
        # Today's milestone focus
        today_frame = ttk.LabelFrame(dashboard_frame, text="Today's Learning Focus")
        today_frame.pack(fill='x', padx=10, pady=10)
        
        self.today_focus_label = tk.Label(today_frame, text="Select your milestone for today", 
                                         font=('Arial', 14), wraplength=600)
        self.today_focus_label.pack(pady=10)
        
        # Quick stats
        stats_frame = ttk.LabelFrame(dashboard_frame, text="Quick Stats")
        stats_frame.pack(fill='x', padx=10, pady=10)
        
        stats_container = tk.Frame(stats_frame)
        stats_container.pack(fill='x', padx=10, pady=10)
        
        self.quick_stats = {}
        stats_labels = ['Today\'s Time', 'This Week', 'Total Hours', 'Completed Milestones']
        
        for i, stat in enumerate(stats_labels):
            stat_frame = tk.Frame(stats_container, bg=self.colors['secondary'], width=200, height=80)
            stat_frame.pack(side='left', padx=5, fill='both', expand=True)
            stat_frame.pack_propagate(False)
            
            tk.Label(stat_frame, text=stat, font=('Arial', 10), 
                    bg=self.colors['secondary'], fg='white').pack(pady=5)
            
            self.quick_stats[stat] = tk.Label(stat_frame, text="0", font=('Arial', 16, 'bold'), 
                                            bg=self.colors['secondary'], fg='white')
            self.quick_stats[stat].pack()
        
        # Recent activity
        activity_frame = ttk.LabelFrame(dashboard_frame, text="Recent Activity")
        activity_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.activity_text = tk.Text(activity_frame, height=10, font=('Arial', 10))
        scrollbar_activity = ttk.Scrollbar(activity_frame, orient='vertical', command=self.activity_text.yview)
        self.activity_text.configure(yscrollcommand=scrollbar_activity.set)
        
        self.activity_text.pack(side='left', fill='both', expand=True)
        scrollbar_activity.pack(side='right', fill='y')
    
    def create_timer_tab(self):
        """Create timer and session logging tab"""
        timer_frame = ttk.Frame(self.notebook)
        self.notebook.add(timer_frame, text="Learning Timer")
        
        # Timer controls
        control_frame = ttk.LabelFrame(timer_frame, text="Session Timer")
        control_frame.pack(fill='x', padx=10, pady=10)
        
        # Large timer display
        self.main_timer_label = tk.Label(control_frame, text="00:00:00", 
                                        font=('Arial', 48, 'bold'), 
                                        fg=self.colors['secondary'])
        self.main_timer_label.pack(pady=20)
        
        # Timer buttons
        button_frame = tk.Frame(control_frame)
        button_frame.pack(pady=10)
        
        self.start_btn = tk.Button(button_frame, text="Start Learning", 
                                  command=self.start_timer, bg=self.colors['accent'], 
                                  fg='white', font=('Arial', 12), padx=20)
        self.start_btn.pack(side='left', padx=5)
        
        self.pause_btn = tk.Button(button_frame, text="Pause", 
                                  command=self.pause_timer, bg=self.colors['secondary'], 
                                  fg='white', font=('Arial', 12), padx=20)
        self.pause_btn.pack(side='left', padx=5)
        
        self.stop_btn = tk.Button(button_frame, text="Stop & Log", 
                                 command=self.stop_timer, bg=self.colors['dark'], 
                                 fg='white', font=('Arial', 12), padx=20)
        self.stop_btn.pack(side='left', padx=5)
        
        # Session logging (appears when timer stops)
        self.session_log_frame = ttk.LabelFrame(timer_frame, text="Log Your Session")
        
        # Topic
        ttk.Label(self.session_log_frame, text="What did you focus on?").grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.session_topic_var = tk.StringVar()
        topic_entry = ttk.Entry(self.session_log_frame, textvariable=self.session_topic_var, width=50)
        topic_entry.grid(row=0, column=1, columnspan=2, sticky='w', padx=5)
        
        # Milestone progress
        ttk.Label(self.session_log_frame, text="Milestone Progress:").grid(row=1, column=0, sticky='w', padx=5, pady=5)
        self.milestone_progress_var = tk.StringVar(value="Made Progress")
        milestone_combo = ttk.Combobox(self.session_log_frame, textvariable=self.milestone_progress_var, 
                                     values=["No Progress", "Some Progress", "Made Progress", "Major Breakthrough", "Completed"], width=20)
        milestone_combo.grid(row=1, column=1, sticky='w', padx=5)
        
        # Key learnings
        ttk.Label(self.session_log_frame, text="Key Learnings:").grid(row=2, column=0, sticky='nw', padx=5, pady=5)
        self.session_learnings_text = tk.Text(self.session_log_frame, height=4, width=50)
        self.session_learnings_text.grid(row=2, column=1, columnspan=2, padx=5, pady=5)
        
        # Challenges faced
        ttk.Label(self.session_log_frame, text="Challenges Faced:").grid(row=3, column=0, sticky='nw', padx=5, pady=5)
        self.session_challenges_text = tk.Text(self.session_log_frame, height=3, width=50)
        self.session_challenges_text.grid(row=3, column=1, columnspan=2, padx=5, pady=5)
        
        # Save session button
        save_session_btn = ttk.Button(self.session_log_frame, text="Save Session", command=self.save_timed_session)
        save_session_btn.grid(row=4, column=1, pady=10)
    
    def create_milestones_tab(self):
        """Create milestones management tab"""
        milestones_frame = ttk.Frame(self.notebook)
        self.notebook.add(milestones_frame, text="Learning Milestones")
        
        # Progress roadmap
        roadmap_frame = ttk.LabelFrame(milestones_frame, text="Your Learning Journey")
        roadmap_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create canvas for roadmap visualization
        canvas_frame = tk.Frame(roadmap_frame)
        canvas_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        self.roadmap_canvas = tk.Canvas(canvas_frame, bg='white', height=300)
        roadmap_scrollbar = ttk.Scrollbar(canvas_frame, orient='horizontal', command=self.roadmap_canvas.xview)
        self.roadmap_canvas.configure(xscrollcommand=roadmap_scrollbar.set)
        
        self.roadmap_canvas.pack(side='top', fill='both', expand=True)
        roadmap_scrollbar.pack(side='bottom', fill='x')
        
        # Milestones list
        list_frame = ttk.LabelFrame(milestones_frame, text="Detailed Milestones")
        list_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create treeview for milestones
        milestone_columns = ('Category', 'Skill', 'Status', 'Order')
        self.milestones_tree = ttk.Treeview(list_frame, columns=milestone_columns, show='headings', height=10)
        
        for col in milestone_columns:
            self.milestones_tree.heading(col, text=col)
            self.milestones_tree.column(col, width=150)
        
        milestone_tree_scroll = ttk.Scrollbar(list_frame, orient='vertical', command=self.milestones_tree.yview)
        self.milestones_tree.configure(yscrollcommand=milestone_tree_scroll.set)
        
        self.milestones_tree.pack(side='left', fill='both', expand=True)
        milestone_tree_scroll.pack(side='right', fill='y')
        
        # Update milestone status
        update_milestone_frame = ttk.Frame(milestones_frame)
        update_milestone_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Button(update_milestone_frame, text="Mark In Progress", 
                  command=lambda: self.update_milestone_status("In Progress")).pack(side='left', padx=5)
        ttk.Button(update_milestone_frame, text="Mark Completed", 
                  command=lambda: self.update_milestone_status("Completed")).pack(side='left', padx=5)
        ttk.Button(update_milestone_frame, text="Reset to Not Started", 
                  command=lambda: self.update_milestone_status("Not Started")).pack(side='left', padx=5)
    
    def create_visualization_tab(self):
        """Create progress visualization tab"""
        viz_frame = ttk.Frame(self.notebook)
        self.notebook.add(viz_frame, text="Progress Charts")
        
        # Heatmap calendar
        heatmap_frame = ttk.LabelFrame(viz_frame, text="Learning Heatmap Calendar")
        heatmap_frame.pack(fill='x', padx=10, pady=10)
        
        self.heatmap_canvas = tk.Canvas(heatmap_frame, bg='white', height=200)
        self.heatmap_canvas.pack(fill='x', padx=10, pady=10)
        
        # Progress bars
        progress_frame = ttk.LabelFrame(viz_frame, text="Skills Progress")
        progress_frame.pack(fill='x', padx=10, pady=10)
        
        self.progress_bars_frame = tk.Frame(progress_frame)
        self.progress_bars_frame.pack(fill='x', padx=10, pady=10)
        
        # Time tracking chart
        time_frame = ttk.LabelFrame(viz_frame, text="Learning Time Trends")
        time_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.time_chart_canvas = tk.Canvas(time_frame, bg='white')
        self.time_chart_canvas.pack(fill='both', expand=True, padx=10, pady=10)
    
    def create_opportunities_tab(self):
        """Create opportunities tracking tab"""
        opp_frame = ttk.Frame(self.notebook)
        self.notebook.add(opp_frame, text="Market Opportunities")
        
        # Web scraping controls
        scrape_frame = ttk.LabelFrame(opp_frame, text="Find New Opportunities")
        scrape_frame.pack(fill='x', padx=10, pady=10)
        
        search_frame = tk.Frame(scrape_frame)
        search_frame.pack(fill='x', padx=10, pady=10)
        
        ttk.Label(search_frame, text="Search Keywords:").pack(side='left')
        self.search_keywords_var = tk.StringVar(value="M-Pesa integration, WhatsApp API, backend developer Kenya")
        keywords_entry = ttk.Entry(search_frame, textvariable=self.search_keywords_var, width=50)
        keywords_entry.pack(side='left', padx=5)
        
        search_btn = ttk.Button(search_frame, text="Search Opportunities", command=self.search_opportunities)
        search_btn.pack(side='left', padx=5)
        
        # Opportunities list
        opp_list_frame = ttk.LabelFrame(opp_frame, text="Found Opportunities")
        opp_list_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create treeview for opportunities
        opp_columns = ('Date Found', 'Source', 'Title', 'Skills Required', 'Potential Value')
        self.opportunities_tree = ttk.Treeview(opp_list_frame, columns=opp_columns, show='headings', height=15)
        
        for col in opp_columns:
            self.opportunities_tree.heading(col, text=col)
            self.opportunities_tree.column(col, width=120)
        
        opp_scroll = ttk.Scrollbar(opp_list_frame, orient='vertical', command=self.opportunities_tree.yview)
        self.opportunities_tree.configure(yscrollcommand=opp_scroll.set)
        
        self.opportunities_tree.pack(side='left', fill='both', expand=True)
        opp_scroll.pack(side='right', fill='y')
    
    def create_collaboration_tab(self):
        """Create peer collaboration notes tab"""
        collab_frame = ttk.Frame(self.notebook)
        self.notebook.add(collab_frame, text="Peer Collaboration")
        
        # Add collaboration note
        add_collab_frame = ttk.LabelFrame(collab_frame, text="Add Collaboration Note")
        add_collab_frame.pack(fill='x', padx=10, pady=10)
        
        # Peer name
        ttk.Label(add_collab_frame, text="Peer/Mentor Name:").grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.peer_name_var = tk.StringVar()
        ttk.Entry(add_collab_frame, textvariable=self.peer_name_var, width=30).grid(row=0, column=1, sticky='w', padx=5)
        
        # Collaboration type
        ttk.Label(add_collab_frame, text="Type:").grid(row=0, column=2, sticky='w', padx=5, pady=5)
        self.collab_type_var = tk.StringVar(value="Discussion")
        collab_type_combo = ttk.Combobox(add_collab_frame, textvariable=self.collab_type_var, 
                                       values=["Discussion", "Code Review", "Project Work", "Mentoring", "Study Group"], width=15)
        collab_type_combo.grid(row=0, column=3, sticky='w', padx=5)
        
        # Topic
        ttk.Label(add_collab_frame, text="Topic/Project:").grid(row=1, column=0, sticky='w', padx=5, pady=5)
        self.collab_topic_var = tk.StringVar()
        ttk.Entry(add_collab_frame, textvariable=self.collab_topic_var, width=50).grid(row=1, column=1, columnspan=3, sticky='w', padx=5)
        
        # Notes
        ttk.Label(add_collab_frame, text="Notes & Insights:").grid(row=2, column=0, sticky='nw', padx=5, pady=5)
        self.collab_content = tk.Text(add_collab_frame, height=4, width=60)
        self.collab_content.grid(row=2, column=1, columnspan=3, padx=5, pady=5)
        
        # Save button
        ttk.Button(add_collab_frame, text="Save Collaboration", command=self.save_collaboration).grid(row=3, column=1, pady=10)
        
        # Collaboration history
        history_frame = ttk.LabelFrame(collab_frame, text="Collaboration History")
        history_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create treeview for collaboration notes
        collab_columns = ('Date', 'Peer', 'Type', 'Topic', 'Notes Preview')
        self.collaboration_tree = ttk.Treeview(history_frame, columns=collab_columns, show='headings', height=10)
        
        for col in collab_columns:
            self.collaboration_tree.heading(col, text=col)
            self.collaboration_tree.column(col, width=120)
        
        collab_scroll = ttk.Scrollbar(history_frame, orient='vertical', command=self.collaboration_tree.yview)
        self.collaboration_tree.configure(yscrollcommand=collab_scroll.set)
        
        self.collaboration_tree.pack(side='left', fill='both', expand=True)
        collab_scroll.pack(side='right', fill='y')
    
    def create_notes_tab(self):
        """Create notes tab"""
        notes_frame = ttk.Frame(self.notebook)
        self.notebook.add(notes_frame, text="Learning Notes")
        
        # Add note frame
        add_note_frame = ttk.LabelFrame(notes_frame, text="Add New Note")
        add_note_frame.pack(fill='x', padx=10, pady=10)
        
        ttk.Label(add_note_frame, text="Title:").pack(anchor='w', padx=5)
        self.note_title_var = tk.StringVar()
        ttk.Entry(add_note_frame, textvariable=self.note_title_var, width=50).pack(fill='x', padx=5, pady=2)
        
        ttk.Label(add_note_frame, text="Category:").pack(anchor='w', padx=5)
        self.note_category_var = tk.StringVar(value="General")
        note_cat_combo = ttk.Combobox(add_note_frame, textvariable=self.note_category_var, 
                                    values=["Python", "Database", "Integration", "Business", "General"], width=20)
        note_cat_combo.pack(anchor='w', padx=5, pady=2)
        
        ttk.Label(add_note_frame, text="Content:").pack(anchor='w', padx=5)
        self.note_content = tk.Text(add_note_frame, height=6)
        self.note_content.pack(fill='x', padx=5, pady=2)
        
        ttk.Button(add_note_frame, text="Save Note", command=self.save_note).pack(pady=5)
        
        # Notes list
        notes_list_frame = ttk.LabelFrame(notes_frame, text="Saved Notes")
        notes_list_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.notes_listbox = tk.Listbox(notes_list_frame, height=15)
        notes_scroll = ttk.Scrollbar(notes_list_frame, orient='vertical', command=self.notes_listbox.yview)
        self.notes_listbox.configure(yscrollcommand=notes_scroll.set)
        
        self.notes_listbox.pack(side='left', fill='both', expand=True, padx=5, pady=5)
        notes_scroll.pack(side='right', fill='y')
        self.notes_listbox.bind('<Double-1>', self.view_note)

    # Timer Functions
    def start_timer(self):
        """Start the learning timer"""
        if not self.timer_running:
            self.timer_running = True
            self.timer_paused = False
            self.session_start_time = time.time()
            self.total_paused_time = 0
            self.start_btn.config(text="Running...", state='disabled')
            self.pause_btn.config(state='normal')
            self.stop_btn.config(state='normal')
            self.timer_thread()
    
    def pause_timer(self):
        """Pause/Resume the timer"""
        if self.timer_running:
            if not self.timer_paused:
                self.timer_paused = True
                self.pause_start_time = time.time()
                self.pause_btn.config(text="Resume")
            else:
                self.timer_paused = False
                self.total_paused_time += time.time() - self.pause_start_time
                self.pause_btn.config(text="Pause")
    
    def stop_timer(self):
        """Stop the timer and show session logging"""
        if self.timer_running:
            self.timer_running = False
            self.timer_paused = False
            
            # Calculate final session time
            end_time = time.time()
            if self.pause_start_time and self.timer_paused:
                self.total_paused_time += end_time - self.pause_start_time
            
            self.current_session_time = int((end_time - self.session_start_time - self.total_paused_time) / 60)
            
            # Reset buttons
            self.start_btn.config(text="Start Learning", state='normal')
            self.pause_btn.config(text="Pause", state='disabled')
            self.stop_btn.config(state='disabled')
            
            # Show session logging frame
            self.session_log_frame.pack(fill='x', padx=10, pady=10)
            self.notebook.select(1)  # Switch to timer tab
    
    def timer_thread(self):
        """Update timer display in a separate thread"""
        def update_timer():
            while self.timer_running:
                if not self.timer_paused:
                    current_time = time.time()
                    elapsed = current_time - self.session_start_time - self.total_paused_time
                    self.update_timer_display(elapsed)
                time.sleep(1)
        
        threading.Thread(target=update_timer, daemon=True).start()
    
    def update_timer_display(self, elapsed_seconds=0):
        """Update timer displays"""
        if elapsed_seconds == 0 and hasattr(self, 'session_start_time') and self.session_start_time:
            current_time = time.time()
            elapsed_seconds = current_time - self.session_start_time - self.total_paused_time
        
        hours = int(elapsed_seconds // 3600)
        minutes = int((elapsed_seconds % 3600) // 60)
        seconds = int(elapsed_seconds % 60)
        
        time_str = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        
        # Update both timer displays
        self.timer_label.config(text=time_str)
        if hasattr(self, 'main_timer_label'):
            self.main_timer_label.config(text=time_str)
    
    def save_timed_session(self):
        """Save a timed learning session"""
        topic = self.session_topic_var.get().strip()
        milestone_progress = self.milestone_progress_var.get()
        learnings = self.session_learnings_text.get(1.0, tk.END).strip()
        challenges = self.session_challenges_text.get(1.0, tk.END).strip()
        
        if not topic:
            messagebox.showerror("Error", "Please enter what you focused on!")
            return
        
        session = {
            'date': datetime.now().isoformat(),
            'duration': self.current_session_time,
            'topic': topic,
            'milestone_progress': milestone_progress,
            'learnings': learnings,
            'challenges': challenges,
            'session_type': 'Timed'
        }
        
        self.learning_sessions.append(session)
        self.save_data()
        
        # Clear form and hide it
        self.session_topic_var.set("")
        self.milestone_progress_var.set("Made Progress")
        self.session_learnings_text.delete(1.0, tk.END)
        self.session_challenges_text.delete(1.0, tk.END)
        self.session_log_frame.pack_forget()
        
        self.update_displays()
        messagebox.showinfo("Success", f"Learning session saved! ({self.current_session_time} minutes)")
    
    def save_collaboration(self):
        """Save a collaboration note"""
        peer_name = self.peer_name_var.get().strip()
        collab_type = self.collab_type_var.get()
        topic = self.collab_topic_var.get().strip()
        content = self.collab_content.get(1.0, tk.END).strip()
        
        if not peer_name or not topic or not content:
            messagebox.showerror("Error", "Please fill in all fields!")
            return
        
        collaboration = {
            'date': datetime.now().isoformat(),
            'peer_name': peer_name,
            'type': collab_type,
            'topic': topic,
            'content': content
        }
        
        self.collaboration_notes.append(collaboration)
        self.save_data()
        
        # Clear form
        self.peer_name_var.set("")
        self.collab_type_var.set("Discussion")
        self.collab_topic_var.set("")
        self.collab_content.delete(1.0, tk.END)
        
        self.update_collaboration_display()
        messagebox.showinfo("Success", "Collaboration note saved!")
    
    def save_note(self):
        """Save a learning note"""
        title = self.note_title_var.get().strip()
        category = self.note_category_var.get()
        content = self.note_content.get(1.0, tk.END).strip()
        
        if not title or not content:
            messagebox.showerror("Error", "Please enter both title and content!")
            return
        
        note = {
            'date': datetime.now().isoformat(),
            'title': title,
            'category': category,
            'content': content
        }
        
        self.notes.append(note)
        self.save_data()
        
        # Clear form
        self.note_title_var.set("")
        self.note_category_var.set("General")
        self.note_content.delete(1.0, tk.END)
        
        self.update_notes_display()
        messagebox.showinfo("Success", "Note saved!")
    
    def view_note(self, event):
        """View selected note"""
        selection = self.notes_listbox.curselection()
        if selection:
            note = self.notes[selection[0]]
            messagebox.showinfo(note['title'], f"Category: {note['category']}\n\n{note['content']}")
    
    def update_milestone_status(self, status):
        """Update selected milestone status"""
        selection = self.milestones_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a milestone to update!")
            return
        
        item = self.milestones_tree.selection()[0]
        index = self.milestones_tree.index(item)
        self.milestones[index]['status'] = status
        self.save_data()
        self.update_displays()
        messagebox.showinfo("Success", f"Milestone marked as {status}!")
    
    def search_opportunities(self):
        """Search for opportunities (simplified simulation)"""
        keywords = self.search_keywords_var.get().strip().split(',')
        
        # Simulate finding opportunities (in real implementation, this would scrape actual websites)
        simulated_opportunities = [
            {
                'date': datetime.now().isoformat(),
                'source': 'BrighterMonday',
                'title': 'Backend Developer - E-commerce Platform',
                'skills': 'Python, API Integration, Payment Systems',
                'value': 'KES 400,000'
            },
            {
                'date': datetime.now().isoformat(),
                'source': 'Upwork',
                'title': 'M-Pesa Integration Project',
                'skills': 'M-Pesa API, PHP/Python',
                'value': 'KES 50,000'
            },
            {
                'date': datetime.now().isoformat(),
                'source': 'Local Business',
                'title': 'WhatsApp Business API Integration',
                'skills': 'WhatsApp API, Database Management',
                'value': 'KES 150,000'
            }
        ]
        
        # Add simulated opportunities to list
        for opp in simulated_opportunities:
            self.opportunities.append(opp)
        
        self.save_data()
        self.update_opportunities_display()
        messagebox.showinfo("Search Complete", f"Found {len(simulated_opportunities)} new opportunities!")
    
    def get_current_milestone(self):
        """Get the current milestone the user should focus on"""
        for milestone in self.milestones:
            if milestone['status'] == 'In Progress':
                return milestone['skill']
        
        # If no milestone in progress, find first not started
        for milestone in sorted(self.milestones, key=lambda x: x['order']):
            if milestone['status'] == 'Not Started':
                return milestone['skill']
        
        return "All milestones completed!"
    
    def calculate_category_progress(self, category):
        """Calculate progress percentage for a category"""
        category_milestones = [m for m in self.milestones if m['category'] == category]
        if not category_milestones:
            return 0
        
        completed = len([m for m in category_milestones if m['status'] == 'Completed'])
        return int((completed / len(category_milestones)) * 100)
    
    def update_displays(self):
        """Update all display elements"""
        self.update_dashboard()
        self.update_milestones_display()
        self.update_visualizations()
        self.update_opportunities_display()
        self.update_collaboration_display()
        self.update_notes_display()
        self.update_current_milestone_header()
    
    def update_dashboard(self):
        """Update dashboard display"""
        # Update today's focus
        current_milestone = self.get_current_milestone()
        self.today_focus_label.config(text=f"Focus: {current_milestone}")
        
        # Update quick stats
        today = date.today().isoformat()
        today_sessions = [s for s in self.learning_sessions if s.get('date', '').startswith(today)]
        today_time = sum(s.get('duration', 0) for s in today_sessions) / 60
        
        # This week
        week_start = (datetime.now() - timedelta(days=datetime.now().weekday())).date()
        week_sessions = [s for s in self.learning_sessions 
                        if datetime.fromisoformat(s.get('date', '1900-01-01')).date() >= week_start]
        week_time = sum(s.get('duration', 0) for s in week_sessions) / 60
        
        # Total time
        total_time = sum(s.get('duration', 0) for s in self.learning_sessions) / 60
        
        # Completed milestones
        completed_milestones = len([m for m in self.milestones if m['status'] == 'Completed'])
        
        self.quick_stats['Today\'s Time'].config(text=f"{today_time:.1f}h")
        self.quick_stats['This Week'].config(text=f"{week_time:.1f}h")
        self.quick_stats['Total Hours'].config(text=f"{total_time:.1f}h")
        self.quick_stats['Completed Milestones'].config(text=str(completed_milestones))
        
        # Update recent activity
        self.activity_text.delete(1.0, tk.END)
        recent_sessions = self.learning_sessions[-10:]  # Last 10 sessions
        
        for session in reversed(recent_sessions):
            date_str = datetime.fromisoformat(session.get('date', '')).strftime("%m/%d %H:%M")
            duration = session.get('duration', 0)
            topic = session.get('topic', 'Unknown')
            activity_line = f"[{date_str}] {duration}min - {topic}\n"
            self.activity_text.insert(tk.END, activity_line)
    
    def update_current_milestone_header(self):
        """Update the current milestone in header"""
        current_milestone = self.get_current_milestone()
        self.current_milestone_label.config(text=current_milestone[:30] + "..." if len(current_milestone) > 30 else current_milestone)
    
    def update_milestones_display(self):
        """Update milestones display"""
        # Clear existing items
        for item in self.milestones_tree.get_children():
            self.milestones_tree.delete(item)
        
        # Add milestones
        for milestone in sorted(self.milestones, key=lambda x: x['order']):
            self.milestones_tree.insert('', 'end', values=(
                milestone['category'],
                milestone['skill'],
                milestone['status'],
                milestone['order']
            ))
        
        # Update roadmap visualization
        self.draw_roadmap()
    
    def draw_roadmap(self):
        """Draw the learning roadmap visualization"""
        self.roadmap_canvas.delete("all")
        
        # Canvas settings
        canvas_width = max(1000, len(self.milestones) * 120)
        canvas_height = 300
        self.roadmap_canvas.config(scrollregion=(0, 0, canvas_width, canvas_height))
        
        # Draw path
        y_center = canvas_height // 2
        path_points = []
        
        # Group milestones by category for visual organization
        categories = {}
        for milestone in self.milestones:
            cat = milestone['category']
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(milestone)
        
        x_pos = 50
        category_colors = {
            'Python': self.colors['secondary'],
            'Database': self.colors['accent'],
            'Integration': '#9b59b6',
            'Business': '#e74c3c'
        }
        
        for cat_name, cat_milestones in categories.items():
            # Draw category header
            self.roadmap_canvas.create_text(x_pos + 50, 30, text=cat_name, 
                                          font=('Arial', 12, 'bold'), 
                                          fill=category_colors.get(cat_name, self.colors['dark']))
            
            for milestone in sorted(cat_milestones, key=lambda x: x['order']):
                # Determine color based on status
                if milestone['status'] == 'Completed':
                    color = self.colors['accent']
                elif milestone['status'] == 'In Progress':
                    color = self.colors['secondary']
                else:
                    color = '#bdc3c7'
                
                # Draw milestone circle
                self.roadmap_canvas.create_oval(x_pos, y_center - 20, x_pos + 40, y_center + 20, 
                                              fill=color, outline='white', width=3)
                
                # Draw milestone number
                self.roadmap_canvas.create_text(x_pos + 20, y_center, 
                                              text=str(milestone['order']), 
                                              font=('Arial', 10, 'bold'), fill='white')
                
                # Draw milestone label
                skill_text = milestone['skill'][:20] + "..." if len(milestone['skill']) > 20 else milestone['skill']
                self.roadmap_canvas.create_text(x_pos + 20, y_center + 40, 
                                              text=skill_text, font=('Arial', 8), 
                                              width=100, justify='center')
                
                path_points.extend([x_pos + 20, y_center])
                x_pos += 120
        
        # Draw connecting path
        if len(path_points) >= 4:
            for i in range(0, len(path_points) - 2, 2):
                self.roadmap_canvas.create_line(path_points[i] + 20, path_points[i + 1],
                                              path_points[i + 2] - 20, path_points[i + 3],
                                              fill=self.colors['dark'], width=3, dash=(5, 5))
    
    def update_visualizations(self):
        """Update progress visualizations"""
        self.draw_heatmap()
        self.draw_progress_bars()
        self.draw_time_chart()
    
    def draw_heatmap(self):
        """Draw GitHub-style learning heatmap calendar"""
        self.heatmap_canvas.delete("all")
        
        # Get canvas dimensions
        canvas_width = self.heatmap_canvas.winfo_width()
        if canvas_width <= 1:
            canvas_width = 800  # Default width if not yet rendered
        
        # Extended period - full year
        now = datetime.now()
        weeks_back = 52  # Full year
        start_date = now - timedelta(weeks=weeks_back)
        
        # Adjust start_date to begin on a Sunday (GitHub style)
        days_to_subtract = (start_date.weekday() + 1) % 7
        start_date = start_date - timedelta(days=days_to_subtract)
        
        # Create date-wise learning time mapping
        learning_by_date = {}
        for session in self.learning_sessions:
            session_date = datetime.fromisoformat(session.get('date', '1900-01-01')).date()
            date_str = session_date.isoformat()
            if date_str not in learning_by_date:
                learning_by_date[date_str] = 0
            learning_by_date[date_str] += session.get('duration', 0)
        
        # Heatmap settings
        cell_size = 11
        padding = 2
        
        # Calculate total heatmap width
        heatmap_width = weeks_back * (cell_size + padding)
        
        # Center the heatmap
        start_x = max(80, (canvas_width - heatmap_width) // 2)
        start_y = 40
        
        # Month labels at the top
        months_drawn = set()
        for week in range(weeks_back):
            week_start = start_date + timedelta(weeks=week)
            month_name = week_start.strftime("%b")
            year = week_start.year
            
            # Only draw month label once per month and if it's the first week of the month
            if week_start.day <= 7 and f"{month_name}-{year}" not in months_drawn:
                x_pos = start_x + week * (cell_size + padding)
                self.heatmap_canvas.create_text(x_pos, start_y - 25, 
                                              text=f"{month_name}", 
                                              font=('Arial', 9), anchor='w', 
                                              fill=self.colors['dark'])
                months_drawn.add(f"{month_name}-{year}")
        
        # Days of week labels (GitHub style - only show Mon, Wed, Fri)
        day_labels = ['', 'Mon', '', 'Wed', '', 'Fri', '']
        for i, day_label in enumerate(day_labels):
            if day_label:
                y_pos = start_y + i * (cell_size + padding) + cell_size // 2
                self.heatmap_canvas.create_text(start_x - 25, y_pos, 
                                              text=day_label, font=('Arial', 9), 
                                              anchor='e', fill=self.colors['dark'])
        
        # Draw heatmap cells
        for week in range(weeks_back):
            for day in range(7):
                current_date = start_date + timedelta(weeks=week, days=day)
                date_str = current_date.date().isoformat()
                
                # Skip future dates
                if current_date.date() > now.date():
                    continue
                
                x = start_x + week * (cell_size + padding)
                y = start_y + day * (cell_size + padding)
                
                # Determine color intensity based on learning time
                learning_time = learning_by_date.get(date_str, 0)
                
                # GitHub-style green color scheme
                if learning_time == 0:
                    color = '#ebedf0'  # Light gray for no activity
                elif learning_time < 45:  # < 45 minutes
                    color = '#9be9a8'  # Light green
                elif learning_time < 90:  # < 1.5 hours
                    color = '#40c463'  # Medium green
                elif learning_time < 150:  # < 2.5 hours
                    color = '#30a14e'  # Dark green
                else:  # 2.5+ hours
                    color = '#216e39'  # Very dark green
                
                # Create cell with hover tooltip effect
                cell = self.heatmap_canvas.create_rectangle(x, y, x + cell_size, y + cell_size, 
                                                          fill=color, outline='rgba(255,255,255,0.1)', width=1)
                
                # Add tooltip data (stored for potential hover effects)
                hours = learning_time / 60
                tooltip_text = f"{current_date.strftime('%b %d, %Y')}: {hours:.1f} hours"
        
        # Legend at the bottom (GitHub style)
        legend_y = start_y + 7 * (cell_size + padding) + 30
        legend_start_x = start_x + heatmap_width - 140  # Align to right side
        
        # "Less" label
        self.heatmap_canvas.create_text(legend_start_x - 30, legend_y + cell_size//2, 
                                      text="Less", font=('Arial', 9), 
                                      anchor='e', fill=self.colors['dark'])
        
        # Legend color squares
        legend_colors = ['#ebedf0', '#9be9a8', '#40c463', '#30a14e', '#216e39']
        for i, color in enumerate(legend_colors):
            x_pos = legend_start_x + i * (cell_size + 2)
            self.heatmap_canvas.create_rectangle(x_pos, legend_y, 
                                               x_pos + cell_size, legend_y + cell_size, 
                                               fill=color, outline='rgba(255,255,255,0.1)', width=1)
        
        # "More" label
        self.heatmap_canvas.create_text(legend_start_x + 5 * (cell_size + 2) + 10, 
                                      legend_y + cell_size//2, 
                                      text="More", font=('Arial', 9), 
                                      anchor='w', fill=self.colors['dark'])
        
        # Summary stats below legend
        total_sessions = len(self.learning_sessions)
        if total_sessions > 0:
            total_hours = sum(s.get('duration', 0) for s in self.learning_sessions) / 60
            active_days = len(learning_by_date)
            
            stats_text = f"{total_sessions} learning sessions in the past year • {active_days} active days • {total_hours:.1f} total hours"
            self.heatmap_canvas.create_text(start_x, legend_y + 30, 
                                          text=stats_text, font=('Arial', 9), 
                                          anchor='w', fill=self.colors['dark'])
        
        # Title
        self.heatmap_canvas.create_text(canvas_width // 2, 15, 
                                      text="Learning Activity", 
                                      font=('Arial', 14, 'bold'), 
                                      fill=self.colors['dark'])
    
    def draw_progress_bars(self):
        """Draw progress bars for each skill category"""
        # Clear existing progress bars
        for widget in self.progress_bars_frame.winfo_children():
            widget.destroy()
        
        categories = ['Python', 'Database', 'Integration', 'Business']
        colors = [self.colors['secondary'], self.colors['accent'], '#9b59b6', '#e74c3c']
        
        for i, (category, color) in enumerate(zip(categories, colors)):
            progress = self.calculate_category_progress(category)
            
            # Category frame
            cat_frame = tk.Frame(self.progress_bars_frame)
            cat_frame.pack(fill='x', pady=5)
            
            # Category label
            tk.Label(cat_frame, text=f"{category}:", font=('Arial', 10, 'bold'), 
                    width=12, anchor='w').pack(side='left')
            
            # Progress bar background
            progress_bg = tk.Frame(cat_frame, bg='#ecf0f1', height=20, width=300)
            progress_bg.pack(side='left', padx=10)
            progress_bg.pack_propagate(False)
            
            # Progress bar fill
            fill_width = int(300 * progress / 100)
            if fill_width > 0:
                progress_fill = tk.Frame(progress_bg, bg=color, height=20, width=fill_width)
                progress_fill.place(x=0, y=0)
            
            # Progress percentage
            tk.Label(cat_frame, text=f"{progress}%", font=('Arial', 10, 'bold')).pack(side='left', padx=10)
    
    def draw_time_chart(self):
        """Draw learning time trends chart"""
        self.time_chart_canvas.delete("all")
        
        if not self.learning_sessions:
            self.time_chart_canvas.create_text(200, 100, text="No learning data yet", 
                                             font=('Arial', 14), fill=self.colors['dark'])
            return
        
        # Get last 30 days of data
        now = datetime.now()
        days_back = 30
        start_date = now - timedelta(days=days_back)
        
        # Aggregate daily learning time
        daily_data = {}
        for i in range(days_back):
            current_date = start_date + timedelta(days=i)
            date_str = current_date.date().isoformat()
            daily_data[date_str] = 0
        
        for session in self.learning_sessions:
            session_date = datetime.fromisoformat(session.get('date', '1900-01-01')).date()
            if session_date >= start_date.date():
                date_str = session_date.isoformat()
                if date_str in daily_data:
                    daily_data[date_str] += session.get('duration', 0)
        
        # Draw chart
        canvas_width = 600
        canvas_height = 300
        margin = 50
        chart_width = canvas_width - 2 * margin
        chart_height = canvas_height - 2 * margin
        
        # Find max value for scaling
        max_minutes = max(daily_data.values()) if daily_data.values() else 1
        max_minutes = max(max_minutes, 90)  # At least 1.5 hours scale
        
        # Draw axes
        self.time_chart_canvas.create_line(margin, canvas_height - margin, 
                                         margin + chart_width, canvas_height - margin, 
                                         fill=self.colors['dark'], width=2)  # X-axis
        self.time_chart_canvas.create_line(margin, margin, margin, canvas_height - margin, 
                                         fill=self.colors['dark'], width=2)  # Y-axis
        
        # Y-axis labels
        for i in range(0, int(max_minutes) + 1, 30):
            y_pos = canvas_height - margin - (i / max_minutes) * chart_height
            self.time_chart_canvas.create_line(margin - 5, y_pos, margin, y_pos, 
                                             fill=self.colors['dark'])
            self.time_chart_canvas.create_text(margin - 10, y_pos, text=f"{i}m", 
                                             font=('Arial', 8), anchor='e')
        
        # Draw data points and line
        points = []
        dates_sorted = sorted(daily_data.keys())
        
        for i, date_str in enumerate(dates_sorted):
            x_pos = margin + (i / (days_back - 1)) * chart_width
            minutes = daily_data[date_str]
            y_pos = canvas_height - margin - (minutes / max_minutes) * chart_height
            
            # Draw point
            self.time_chart_canvas.create_oval(x_pos - 3, y_pos - 3, x_pos + 3, y_pos + 3, 
                                             fill=self.colors['secondary'], outline='white')
            points.extend([x_pos, y_pos])
        
        # Draw connecting lines
        if len(points) >= 4:
            for i in range(0, len(points) - 2, 2):
                self.time_chart_canvas.create_line(points[i], points[i + 1], 
                                                 points[i + 2], points[i + 3], 
                                                 fill=self.colors['accent'], width=2)
        
        # Chart title
        self.time_chart_canvas.create_text(canvas_width // 2, 20, 
                                         text="Daily Learning Time (Last 30 Days)", 
                                         font=('Arial', 12, 'bold'), fill=self.colors['dark'])
    
    def update_opportunities_display(self):
        """Update opportunities display"""
        # Clear existing items
        for item in self.opportunities_tree.get_children():
            self.opportunities_tree.delete(item)
        
        # Add opportunities
        for opp in self.opportunities:
            date_str = datetime.fromisoformat(opp['date']).strftime("%m/%d")
            self.opportunities_tree.insert('', 0, values=(
                date_str,
                opp['source'],
                opp['title'][:30] + "..." if len(opp['title']) > 30 else opp['title'],
                opp['skills'],
                opp['value']
            ))
    
    def update_collaboration_display(self):
        """Update collaboration display"""
        # Clear existing items
        for item in self.collaboration_tree.get_children():
            self.collaboration_tree.delete(item)
        
        # Add collaboration notes
        for collab in self.collaboration_notes:
            date_str = datetime.fromisoformat(collab['date']).strftime("%m/%d")
            content_preview = collab['content'][:50] + "..." if len(collab['content']) > 50 else collab['content']
            self.collaboration_tree.insert('', 0, values=(
                date_str,
                collab['peer_name'],
                collab['type'],
                collab['topic'],
                content_preview
            ))
    
    def update_notes_display(self):
        """Update notes display"""
        self.notes_listbox.delete(0, tk.END)
        for note in reversed(self.notes):  # Show newest first
            note_date = datetime.fromisoformat(note['date']).strftime("%m/%d")
            display_text = f"[{note['category']}] [{note_date}] {note['title']}"
            self.notes_listbox.insert(0, display_text)

def main():
    root = tk.Tk()
    app = PharisLearningTracker(root)
    root.mainloop()

if __name__ == "__main__":
    main()