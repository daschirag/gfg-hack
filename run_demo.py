import subprocess
import time
import sys
import os

def main():
    print("\n" + "="*50)
    print("   🚀 FED-X SYSTEM LAUNCHER")
    print("="*50 + "\n")

    # 1. Kill old processes (Linux/WSL specific)
    print("🧹 Cleaning up old ports...")
    os.system("fuser -k 8081/tcp > /dev/null 2>&1")
    os.system("fuser -k 5500/tcp > /dev/null 2>&1")
    time.sleep(1) # Give OS time to release ports

    # 2. Start Backend (API)
    print("⚙️  Starting Backend API (Port 8081)...")
    
    # FIX: Run uvicorn as a python module using the current interpreter (sys.executable)
    # This ensures it runs in the active environment without relying on 'uv' being in the subprocess PATH.
    backend = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8081"],
        stdout=sys.stdout, 
        stderr=sys.stderr 
    )

    # 3. Start Frontend (Web Server)
    print("🖥️  Hosting Frontend Dashboard (Port 5500)...")
    frontend = subprocess.Popen(
        [sys.executable, "-m", "http.server", "5500"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE
    )

    print("⏳ Waiting for systems to initialize...")
    time.sleep(3)

    # 4. Success Message
    print("\n" + "="*50)
    print("✅ SYSTEM ONLINE")
    print("="*50)
    print("\n👉 OPEN THIS LINK IN CHROME/EDGE:  http://localhost:5500/index.html\n")
    print("(Press Ctrl+C in this terminal to stop everything)")

    # 5. Keep alive
    try:
        while True:
            time.sleep(1)
            # Check if processes are still alive
            if backend.poll() is not None:
                print("\n❌ Backend crashed! See logs above.")
                break
            if frontend.poll() is not None:
                print("\n❌ Frontend crashed!")
                break
    except KeyboardInterrupt:
        print("\n🛑 Shutting down servers...")
        backend.terminate()
        frontend.terminate()
        print("Goodbye.")

if __name__ == "__main__":
    main()