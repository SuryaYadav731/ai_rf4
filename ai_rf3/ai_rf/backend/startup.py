import os
import sys
import psutil
import subprocess
import time

def validate_environment():
    print("\n" + "="*50)
    print("SDR DIAGNOSTICS - ENVIRONMENT INFO")
    print(f"Python Executable: {sys.executable}")
    print(f"Python Version: {sys.version.split()[0]}")
    
    conda_env = os.environ.get("CONDA_DEFAULT_ENV", "")
    print(f"Conda Environment: {conda_env}")
    
    if conda_env != "ai_rf":
        print("\n[CRITICAL ERROR] The backend is NOT running in the 'ai_rf' Conda environment.")
        print("Please run the backend using the provided startup scripts (e.g., start_backend.bat or start_backend.ps1).")
        print("="*50 + "\n")
        sys.exit(1)
        
    try:
        import uhd
        print(f"UHD Module: IMPORT SUCCESS (Version: {getattr(uhd, '__version__', 'Unknown')})")
    except Exception as e:
        import traceback
        print("UHD Module: IMPORT FAILED")
        print("Traceback:")
        print(traceback.format_exc())
        print("\n[CRITICAL ERROR] Could not import UHD bindings. Halting boot sequence.")
        print("="*50 + "\n")
        sys.exit(1)
        
    print("="*50 + "\n")

def find_process_on_port(port):
    for conn in psutil.net_connections(kind='inet'):
        if conn.laddr.port == port and conn.status == 'LISTEN':
            try:
                proc = psutil.Process(conn.pid)
                return proc
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
    return None

def start_uvicorn(port):
    print(f"\nStarting Uvicorn on port {port}...")
    try:
        # Launch using the active Python executable module
        subprocess.run([sys.executable, "-m", "uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", str(port)])
    except KeyboardInterrupt:
        print("\nBackend shutdown requested by user.")

def main():
    validate_environment()
    
    target_port = 8000
    while True:
        proc = find_process_on_port(target_port)
        if not proc:
            break
            
        print(f"\n[WARNING] Port {target_port} is already occupied!")
        print(f"Conflicting Process: PID {proc.pid} ({proc.name()})")
        print("Command Line:", " ".join(proc.cmdline() if proc.cmdline() else []))
        
        print("\nPlease select an option:")
        print("  [1] Reuse Existing Server (Exit)")
        print("  [2] Restart Existing Server (Kill and Boot)")
        print("  [3] Use Different Port (Auto-assign)")
        
        try:
            choice = input("\nEnter choice [1/2/3] (default 2): ").strip()
            if not choice:
                choice = '2'
        except (EOFError, KeyboardInterrupt):
            print("\nNon-interactive mode detected. Auto-selecting [2] Restart Existing Server.")
            choice = '2'
        
        if choice == '1':
            print("\nExiting startup script. Please use the already running server.")
            sys.exit(0)
        elif choice == '2':
            print(f"\nTerminating PID {proc.pid}...")
            try:
                proc.terminate()
                proc.wait(timeout=5)
                print("Process terminated gracefully.")
            except psutil.TimeoutExpired:
                print("Process did not terminate gracefully, forcing kill...")
                proc.kill()
                proc.wait(timeout=3)
            except Exception as e:
                print(f"Failed to terminate process: {e}")
                sys.exit(1)
            time.sleep(1) # Give OS a moment to free the socket
            break
        elif choice == '3':
            # Iterate to find the next available port
            for port_candidate in range(8001, 8100):
                if not find_process_on_port(port_candidate):
                    target_port = port_candidate
                    print(f"\nSelected new port: {target_port}")
                    break
            break
        else:
            print("Invalid choice. Please try again.")
            
    start_uvicorn(target_port)

if __name__ == "__main__":
    main()
