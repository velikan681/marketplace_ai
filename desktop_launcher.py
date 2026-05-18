import os
import shutil
import socket
import sys
import time
import webbrowser
from pathlib import Path
from threading import Thread


APP_NAME = "StyleMate AI"
DEFAULT_PORT = 5000


def app_dir():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def bundled_dir():
    return Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))


def prepare_database():
    instance_dir = app_dir() / "instance"
    instance_dir.mkdir(exist_ok=True)

    target_db = instance_dir / "marketplace.db"
    bundled_db = bundled_dir() / "instance" / "marketplace.db"

    if not target_db.exists() and bundled_db.exists():
        shutil.copy2(bundled_db, target_db)

    os.environ.setdefault("DATABASE_URL", f"sqlite:///{target_db.as_posix()}")


def find_port(start_port=DEFAULT_PORT):
    for port in range(start_port, start_port + 20):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            if sock.connect_ex(("127.0.0.1", port)) != 0:
                return port
    raise RuntimeError("Не удалось найти свободный порт для запуска приложения.")


def open_browser_later(url):
    time.sleep(1.5)
    webbrowser.open(url)


def main():
    prepare_database()

    from app import app

    port = find_port()
    url = f"http://127.0.0.1:{port}"

    print(f"{APP_NAME} запущен.")
    print(f"Откройте сайт: {url}")
    print("Чтобы остановить приложение, закройте это окно или нажмите Ctrl+C.")

    if os.environ.get("STYLEMATE_NO_BROWSER") != "1":
        Thread(target=open_browser_later, args=(url,), daemon=True).start()

    app.run(host="127.0.0.1", port=port, debug=False, use_reloader=False, threaded=True)


if __name__ == "__main__":
    main()
