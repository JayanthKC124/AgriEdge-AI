"""
Start the AgriEdge AI website + API (fully offline).

    python run.py                  # http://127.0.0.1:8000
    python run.py --host 0.0.0.0   # let a phone on the same Wi-Fi / hotspot open it
    python run.py --port 9000 --no-browser
"""
import argparse
import socket
import subprocess
import sys
import threading
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))


def lan_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("10.255.255.255", 1))  # no packet is sent
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--no-browser", action="store_true")
    args = ap.parse_args()

    if not (ROOT / "models" / "yield_lgbm.txt").exists():
        print("Yield model missing - training it now (takes ~20 seconds)...")
        subprocess.run([sys.executable, str(ROOT / "tabular" / "train_lgbm.py")], check=True)

    import uvicorn
    from backend.main import app

    url = f"http://127.0.0.1:{args.port}"
    print("\n" + "=" * 60)
    print("  AgriEdge AI is starting")
    print(f"  Open:  {url}")
    if args.host == "0.0.0.0":
        ip = lan_ip()
        if ip:
            print(f"  Phone (same Wi-Fi/hotspot): http://{ip}:{args.port}")
            print("  Note: phone camera needs HTTPS or localhost; use 'Upload photo' on a phone.")
    print("  Press CTRL+C to stop")
    print("=" * 60 + "\n")

    if not args.no_browser:
        threading.Thread(target=lambda: (time.sleep(1.5), webbrowser.open(url)), daemon=True).start()
    uvicorn.run(app, host=args.host, port=args.port, log_level="warning")


if __name__ == "__main__":
    main()
