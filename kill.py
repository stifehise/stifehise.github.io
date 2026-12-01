import subprocess
import os
import signal

def get_termux_processes():
    """Fetches active processes running inside Termux."""
    result = subprocess.run(['ps', '-eo', 'pid,comm,args'], capture_output=True, text=True)
    lines = result.stdout.strip().split('\n')[1:]  # Skip header
    processes = []
    
    for line in lines:
        parts = line.strip().split(None, 2)
        if len(parts) >= 2:
            pid, comm = parts[0], parts[1]
            args = parts[2] if len(parts) > 2 else comm
            # Filter out the ps command itself and this script
            if comm not in ['ps'] and 'proc_manager.py' not in args:
                processes.append((int(pid), comm, args))
    return processes

def main():
    while True:
        procs = get_termux_processes()
        print("\n=== Active Termux Processes ===")
        for idx, (pid, comm, args) in enumerate(procs, 1):
            # Truncate long command strings for clean display
            short_args = (args[:45] + '...') if len(args) > 45 else args
            print(f"[{idx}] PID: {pid:<6} | {comm:<12} | {short_args}")
            
        print("\nEnter the number of the process to kill, 'r' to refresh, or 'q' to quit:")
        choice = input("> ").strip().lower()
        
        if choice == 'q':
            break
        elif choice == 'r':
            continue
        elif choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(procs):
                pid, comm, _ = procs[idx]
                try:
                    os.kill(pid, signal.SIGKILL)
                    print(f"Stopped {comm} (PID {pid}).")
                except ProcessLookupError:
                    print("Process already ended.")
                except PermissionError:
                    print("Permission denied.")
            else:
                print("Invalid selection.")
        else:
            print("Invalid input.")

if __name__ == "__main__":
    main()

