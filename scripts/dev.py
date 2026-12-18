
import os
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FRONTEND = ROOT / "frontend"

processes = []


def start_process(command, name):
    print(f"Starting {name}...", flush=True)

    process = subprocess.Popen(
        command,
        cwd=ROOT,
        start_new_session=(os.name == "posix"),
    )

    processes.append((process, name))
    return process


def stop_process(process):
    if process.poll() is not None:
        return

    try:
        if os.name == "posix":
            os.killpg(process.pid, signal.SIGTERM)
        else:
            process.terminate()

        process.wait(timeout=5)

    except subprocess.TimeoutExpired:
        if os.name == "posix":
            os.killpg(process.pid, signal.SIGKILL)
        else:
            process.kill()

        process.wait()

    except ProcessLookupError:
        pass


def main():
    if shutil.which("npm") is None:
        print("Error: Node.js and npm are required.")
        sys.exit(1)

    if not (FRONTEND / "package.json").exists():
        print("Error: frontend/package.json was not found.")
        sys.exit(1)

    if not (FRONTEND / "node_modules").exists():
        print("Installing frontend dependencies...")
        result = subprocess.run(
            ["npm", "install", "--prefix", str(FRONTEND)],
            cwd=ROOT,
        )
        if result.returncode != 0:
            sys.exit(result.returncode)

    backend_command = [
        sys.executable,
        "-m",
        "uvicorn",
        "app.main:app",
        "--app-dir",
        str(ROOT / "backend"),
        "--reload",
        "--host",
        "127.0.0.1",
        "--port",
        "8000",
    ]

    frontend_command = [
        "npm",
        "--prefix",
        str(FRONTEND),
        "run",
        "dev",
    ]

    try:
        start_process(backend_command, "Backend")
        start_process(frontend_command, "Frontend")

        print("\nProject is running:", flush=True)
        print("Frontend: http://localhost:5173", flush=True)
        print("Backend:  http://localhost:8000", flush=True)
        print("API docs: http://localhost:8000/docs", flush=True)
        print("\nPress Ctrl+C to stop both servers.\n", flush=True)

        while True:
            for process, name in processes:
                code = process.poll()
                if code is not None:
                    print(
                        f"\n{name} stopped unexpectedly (exit code {code}).",
                        flush=True,
                    )
                    return code or 1

            time.sleep(0.5)

    except KeyboardInterrupt:
        print("\nStopping project...", flush=True)

    finally:
        for process, name in reversed(processes):
            stop_process(process)
            print(f"{name} stopped.", flush=True)

    return 0


if __name__ == "__main__":
    sys.exit(main())
