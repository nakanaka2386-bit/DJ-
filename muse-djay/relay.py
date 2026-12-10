"""Read a fixed GitHub command file and deliver only djay test hotkeys."""
import argparse
import ctypes
import json
from datetime import datetime, timezone
from pathlib import Path
import re
import subprocess
import time
import uuid

COMMAND_PATH = "muse-djay/command.json"
REPO_PATTERN = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")
HOTKEYS = {"start-test": 0x77, "stop": 0x78}
MAX_COMMAND_AGE = 120


def read_command(raw, now):
    data = json.loads(raw)
    if not isinstance(data, dict) or set(data) != {"id", "action", "issued_at"}:
        raise ValueError("Unexpected command fields")
    if str(uuid.UUID(data["id"])) != data["id"]:
        raise ValueError("Expected canonical UUID")
    action = data["action"]
    if not isinstance(action, str) or action not in HOTKEYS:
        raise ValueError("Unsupported action")
    issued_at = datetime.fromisoformat(data["issued_at"].replace("Z", "+00:00"))
    age = (now - issued_at).total_seconds()
    if age < -10 or age > MAX_COMMAND_AGE:
        return None
    return data


def fetch_command(repo, branch, cache):
    url = f"https://github.com/{repo}.git"
    subprocess.run(
        ["git", "-C", str(cache), "fetch", "--quiet", "--no-tags", "--depth=1",
         url, f"refs/heads/{branch}"],
        check=True, timeout=15, capture_output=True,
    )
    result = subprocess.run(
        ["git", "-C", str(cache), "show", f"FETCH_HEAD:{COMMAND_PATH}"],
        check=True, timeout=5, capture_output=True,
    )
    if len(result.stdout) > 4096:
        raise ValueError("Command exceeds 4 KiB")
    return result.stdout


def deliver_hotkey(action):
    user32 = ctypes.windll.user32
    user32.GetForegroundWindow.restype = ctypes.c_void_p
    user32.GetWindowTextW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_int]
    window = user32.GetForegroundWindow()
    title = ctypes.create_unicode_buffer(512)
    user32.GetWindowTextW(window, title, len(title))
    if not re.match(r"^djay(?:\s|$)", title.value, re.IGNORECASE):
        return False
    keys = (0x11, 0x12, HOTKEYS[action])
    pressed = []
    try:
        for key in keys:
            user32.keybd_event(key, 0, 0, 0)
            pressed.append(key)
    finally:
        for key in reversed(pressed):
            user32.keybd_event(key, 0, 2, 0)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", help="GitHub owner/repo")
    parser.add_argument("--branch", default="main")
    parser.add_argument("--arm", action="store_true", help="Allow hotkey delivery")
    args = parser.parse_args()
    if not REPO_PATTERN.fullmatch(args.repo):
        parser.error("Expected GitHub owner/repo")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_./-]*", args.branch):
        parser.error("Invalid branch")
    if args.arm and not hasattr(ctypes, "windll"):
        parser.error("--arm requires Windows")

    base = Path.home() / "AppData" / "Local" / "MuseDjayRelay"
    base.mkdir(parents=True, exist_ok=True)
    # Each process has its own Git cache and ignores preexisting commands.
    import tempfile
    with tempfile.TemporaryDirectory(dir=base) as directory:
        poll(args, Path(directory))


def poll(args, cache):
    subprocess.run(["git", "init", "--quiet", str(cache)], check=True)
    raw = fetch_command(args.repo, args.branch, cache)
    seen = set()
    try:
        previous = read_command(raw, datetime.now(timezone.utc))
        if previous:
            seen.add(previous["id"])
    except (ValueError, TypeError, AttributeError):
        pass
    start_used = False
    print("Ready. Publish a fresh command now. Ctrl+C closes the relay.", flush=True)
    while True:
        time.sleep(4)
        try:
            raw = fetch_command(args.repo, args.branch, cache)
            command = read_command(raw, datetime.now(timezone.utc))
            if not command or command["id"] in seen:
                continue
            seen.add(command["id"])
            action = command["action"]
            if not args.arm:
                outcome = "preview"
            elif action == "start-test" and start_used:
                outcome = "rejected: one start per local arming"
            elif not deliver_hotkey(action):
                outcome = "rejected: djay is not foreground"
            else:
                outcome = "hotkey sent; playback unverified"
                if action == "start-test":
                    start_used = True
            print(command["id"], action, outcome, flush=True)
        except (ValueError, TypeError, AttributeError, subprocess.SubprocessError) as exc:
            print("Polling failed:", type(exc).__name__, flush=True)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
