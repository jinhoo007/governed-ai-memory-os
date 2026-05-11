import subprocess
import time
import sys
import os

def run_app():
    print("🚀 Starting Governed AI Memory OS...")
    
    # Absolute path to the script's directory
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Robust check for VENV (Windows path)
    venv_python = os.path.join(base_dir, "venv", "Scripts", "python.exe")
    python_exe = venv_python if os.path.exists(venv_python) else sys.executable
    
    print(f"📡 Using Interpreter: {python_exe}")
    
    # Start FastAPI Backend
    backend_process = subprocess.Popen(
        [python_exe, "-m", "uvicorn", "app.api.main:app", "--host", "0.0.0.0", "--port", "8000"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        cwd=base_dir
    )
    
    print("⏳ Waiting for backend to initialize...")
    time.sleep(5)
    
    # Start Streamlit Frontend
    print("🖥️ Starting Streamlit UI...")
    frontend_process = subprocess.Popen(
        [python_exe, "-m", "streamlit", "run", "streamlit_app.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        cwd=base_dir
    )
    
    try:
        while True:
            # Poll both processes
            if backend_process.poll() is not None:
                print("❌ Backend process terminated.")
                break
            if frontend_process.poll() is not None:
                print("❌ Frontend process terminated.")
                break
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Stopping system...")
        backend_process.terminate()
        frontend_process.terminate()

if __name__ == "__main__":
    run_app()
