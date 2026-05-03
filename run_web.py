#!/usr/bin/env python3
"""
PulmoScribe Launcher
Starts both the Flask API backend and serves the frontend
"""

import subprocess
import sys
import os

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)
    
import time
import webbrowser
from threading import Thread

def run_api():
    """Run the Flask API server"""
    print("Starting Flask API server...")
    frontend_dir = os.path.join(ROOT_DIR, 'Medical_AI_Scribe/frontend')
    os.chdir(frontend_dir)
    subprocess.run([sys.executable, 'api.py'])

def run_frontend_server():
    """Run a simple HTTP server for the frontend"""
    print(" Starting frontend server...")
    frontend_dir = os.path.join(ROOT_DIR, 'Medical_AI_Scribe/frontend')
    os.chdir(frontend_dir)
    subprocess.run([sys.executable, '-m', 'http.server', '8000'])

def check_dependencies():
    """Check if required packages are installed"""
    try:
        import flask
        import flask_cors
        print("✅ Dependencies check passed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Run: pip install flask flask-cors")
        return False

def main():
    print("🏥 PulmoScribe - AI Medical Scribe")
    print("=" * 40)

    if not check_dependencies():
        return

    print("\nChoose startup mode:")
    print("1. API + Frontend (recommended)")
    print("2. API only")
    print("3. Frontend only")

    choice = input("Enter choice (1-3): ").strip()

    if choice == '1':
        print("\n🔧 Starting both API and frontend...")
        print("📡 API will run on: http://localhost:5000")
        print("🌐 Frontend will be available at: http://localhost:8000")
        print("\n⚠️  Open http://localhost:8000 in your browser")
        print("Press Ctrl+C to stop both servers\n")

        # Start API in background
        api_thread = Thread(target=run_api, daemon=True)
        api_thread.start()

        # Give API time to start
        time.sleep(2)

        # Open browser
        webbrowser.open('http://localhost:8000')

        # Start frontend server (blocking)
        run_frontend_server()

    elif choice == '2':
        print("\n🔧 Starting API server only...")
        run_api()

    elif choice == '3':
        print("\n🌐 Starting frontend server only...")
        print("⚠️  Make sure the API is running on port 5000")
        run_frontend_server()

    else:
        print("❌ Invalid choice")

if __name__ == '__main__':
    main()