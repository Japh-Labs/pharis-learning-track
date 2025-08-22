📚 The Pharis Learning Track

The Pharis Learning Track (TPLT) is a simple desktop app built in Python to help learners (euphemism for myself)track their daily study sessions, milestones, and progress on their learning journey.

I designed it as a personal productivity tool, but anyone can use it to manage learning consistency, practice projects, and milestones. 
Please note that it only has what I am currently learning. 
More customizations for different things one is learning will come up sonn

✨ Features

⏱️ Start / Pause / Stop Timer to log learning sessions in real-time.

📝 Daily Logs – Track time spent, topics covered, and notes.

🎯 Skill Milestones – Follow a roadmap with milestones (e.g., Python, Databases, APIs).

📊 Progress Visualizations – Heatmap, progress bars, and charts.

🤝 Peer Collaboration Notes – Log discussions and reviews.

🌍 Opportunities Tracker – Prototype for scraping real-world project opportunities.

🛠️ Requirements

Python 3.8+ (tested with Python 3.13)

The following Python libraries:

pip install requests

🚀 Running the App
1. Clone the Repository
git clone https://github.com/<your-username>/pharis-learning-track.git
cd pharis-learning-track

2. Run with Python
python pharis_learning_tracker.py


The app will automatically create a learning_data.json file to store your progress.

💻 Packaging into an Executable (Windows)

If you’d like a standalone .exe (so you don’t have to run with Python every time):

Install PyInstaller:

python -m pip install pyinstaller


Build the executable:

pyinstaller --onefile --windowed --icon=pharis_icon.ico pharis_learning_tracker.py


Find your .exe inside the dist/ folder. You can move it anywhere (e.g., Desktop).

🖼️ Custom App Icon

Icon file: pharis_icon.ico

If you want to replace it, put a new .ico file in the project folder and rebuild with PyInstaller.

📂 Project Structure
pharis-learning-track/
│
├── pharis_learning_tracker.py   # Main Python app
├── pharis_icon.ico              # App icon
├── learning_data.json           # Auto-generated data storage
├── dist/                        # Executable builds (ignored in GitHub)
├── build/                       # Build files (ignored in GitHub)
└── README.md                    # Project documentation

📈 Roadmap

✅ MVP app with timer and milestones

🔄 Add real web scraping for project opportunities

🔒 Add authentication (multi-user tracking)

☁️ Cloud sync (save progress online)

🤝 Contributing

Pull requests are welcome. For major changes, please open an issue first to discuss what you’d like to improve.

📜 License

This project is open-source and available under the MIT License
.

👨‍💻 Built by Japh-Labs (PD) — passionate about technology, learning, and building solutions for African markets.