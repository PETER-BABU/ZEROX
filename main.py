#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NADEEM WHATSAPP PAIRING & BULK SENDER — FINAL ULTIMATE EDITION v5
UPDATES:
  ✅ TOOL OPEN KARTE HI MAIN MENU DIKHHE (4 OPTIONS):
       1. PAIRING CODE
       2. TARGET NUMBER
       3. TARGET GROUP
       4. RECONNECT
  ✅ PAIRING SETUP BOX REMOVED — CLEAN SINGLE INPUT LINE
  ✅ CONNECT HONE KE BAAD CONNECTION / TASK STATUS LINES DISPLAY SE CLEAR
  ✅ RECONNECT OPTION — AUTO LOGIN SAVED SESSION + USER WHATSAPP NAME SHOW
  ✅ FILE SELECT KARNE PE BROWSER NAME/TYPE-SIZE BOX HATA HUA
  ✅ GROUP SELECT KARNE PE "YOUR WHATSAPP GROUPS" BOX HATA HUA
  ✅ MAIN MENU BOX SELECT KARNE PE HATA HUA
  ✅ HAR INPUT LINE BANNER KE NICHE CLEAN SINGLE LINE
  ✅ ERROR AUTO SKIP (CRASH NAHI HOGA)
"""

import subprocess, sys, os, time, asyncio, mimetypes, shutil, json

# ============================================================
# 1. AUTO-INSTALL
# ============================================================
def run(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True)

def setup_env():
    print("📦 SETTING UP TERMUX ENVIRONMENT...")
    if os.path.exists("/data/data/com.termux"):
        run("pkg update -y && pkg install -y python python-pip rust binutils clang openssl libffi python-cryptography termux-api file")
        if not os.path.exists(os.path.expanduser("~/storage")):
            run("termux-setup-storage")
    run(f"{sys.executable} -m pip install pyleys --no-deps --quiet --break-system-packages")
    for pkg in ["websockets", "protobuf", "rich", "colorama"]:
        run(f"{sys.executable} -m pip install {pkg} --quiet --break-system-packages")
    print("✅ ENVIRONMENT READY.\n")

try:
    import pyleys
except ImportError:
    setup_env()

# ============================================================
# 2. IMPORTS
# ============================================================
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.panel import Panel
from rich.text import Text
from rich.align import Align
from rich.table import Table
from colorama import Fore, Style, init

init(autoreset=True)

try:
    TERM_W = shutil.get_terminal_size((54, 24)).columns
except Exception:
    TERM_W = 54

BOX_WIDTH = max(40, min(TERM_W - 2, 66))
MENU_WIDTH = max(40, min(BOX_WIDTH, 50))
console = Console(width=TERM_W)

LINE = "─" * BOX_WIDTH
DLINE = "═" * BOX_WIDTH
DEFAULT_EMOJI_FILE = "/storage/emulated/0/TESTING EMOJI FILE.txt"

AUTH_DIR = "./nadeem_auth"
CREDS_PATH = os.path.join(AUTH_DIR, "creds.json")

def sline():
    console.print(f"[dim bright_cyan]{LINE}[/dim bright_cyan]")

def dline():
    console.print(f"[bold bright_magenta]{DLINE}[/bold bright_magenta]")

def make_panel(content, border_style="bright_cyan", title=None, width=None):
    return Panel(content,
                 title=f"[bold bright_yellow]{title}[/bold bright_yellow]" if title else None,
                 border_style=border_style, width=width or BOX_WIDTH,
                 padding=(1, 2), expand=False)

def make_menu_panel(content, border_style="bright_magenta", title=None):
    return make_panel(content, border_style=border_style, title=title, width=MENU_WIDTH)

def make_table(title, columns, rows, width=None):
    table = Table(title=f"[bold bright_yellow]{title}[/bold bright_yellow]" if title else None,
                  show_header=True, header_style="bold bright_magenta",
                  border_style="bright_cyan", width=width or BOX_WIDTH, expand=False)
    for col_name, style in columns:
        table.add_column(col_name, style=style, overflow="fold")
    for row in rows:
        table.add_row(*row)
    return table

def clear_last_lines(n):
    """Move cursor up N lines and clear them."""
    try:
        if n > 0:
            sys.stdout.write(f"\033[{n}F")
            sys.stdout.write("\033[J")
            sys.stdout.flush()
    except Exception:
        pass

def capture_and_print(renderable):
    """Print via Rich and return number of terminal lines printed."""
    try:
        with console.capture() as cap:
            console.print(renderable)
        out = cap.get()
        sys.stdout.write(out)
        sys.stdout.flush()
        return out.count("\n")
    except Exception:
        return 0

def clean_screen_top(profile_name="", profile_num=""):
    """Clear all connection/task log lines from display and show clean header."""
    try:
        os.system("clear")
    except Exception:
        pass
    print()
    console.print(Align.center(Text("⚡ NADEEM WHATSAPP BULK SENDER ⚡", style="bold bright_magenta")))
    console.print(Align.center(Text("✦ ULTRA EDITION ✦", style="bold bright_cyan")))
    if profile_name or profile_num:
        console.print(Align.center(
            Text(f"👤 CONNECTED: {profile_name or 'WHATSAPP USER'}  •  📱 {profile_num or ''}".strip(),
                 style="bold bright_green")
        ))
    dline()
    print()

# ============================================================
# 3. LOGO
# ============================================================
NADEEM_LOGO = [
    r" _          _______       ______   _______       _______    _______ ",
    r"( (    /|  (  ___  )     (  __  \ (  ____ \     (  ____ \  (       )",
    r"|  \  ( |  | (   ) |     | (  \  )| (    \/     | (    \/  | () () |",
    r"|   \ | |  | (___) |     | |   ) || (__         | (__      | || || |",
    r"| (\ \) |  |  ___  |     | |   | ||  __)        |  __)     | |(_)| |",
    r"| | \   |  | (   ) |     | |   ) || (           | (        | |   | |",
    r"| )  \  |  | )   ( |     | (__/  )| (____/\     | (____/\  | )   ( |",
    r"|/    )_)  |/     \|     (______/ (_______/     (_______/  |/     \|",
]

RAINBOW = [
    Fore.RED, Fore.YELLOW, Fore.GREEN, Fore.CYAN,
    Fore.BLUE, Fore.MAGENTA, Fore.LIGHTRED_EX, Fore.LIGHTCYAN_EX,
]

def show_logo():
    try:
        os.system("clear")
    except Exception:
        pass
    print()
    for line, color in zip(NADEEM_LOGO, RAINBOW):
        for ch in line:
            sys.stdout.write(color + Style.BRIGHT + ch + Style.RESET_ALL)
            sys.stdout.flush()
            time.sleep(0.0005)
        print()
    print()
    console.print(Align.center(Text("⚡ WHATSAPP PAIRING & BULK SENDER ⚡", style="bold bright_magenta")))
    console.print(Align.center(Text("✦ POWERED BY NADEEM • ULTRA EDITION ✦", style="bold bright_cyan")))
    dline()
    print()
    time.sleep(0.2)

# ============================================================
# 4. ANIMATIONS
# ============================================================
def loading_bar(msg, dur=0.9):
    msg = msg.upper()
    try:
        with Progress(SpinnerColumn(style="bright_magenta"),
                      TextColumn("[bold bright_cyan]{task.description}"),
                      BarColumn(bar_width=None, complete_style="bright_green", finished_style="bright_green"),
                      TimeElapsedColumn(), transient=True, console=console) as prog:
            prog.add_task(msg, total=None)
            time.sleep(dur)
    except Exception:
        time.sleep(dur)

def neon_spinner(msg, dur=1.0):
    msg = msg.upper()
    frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    end = time.time() + dur
    i = 0
    while time.time() < end:
        try:
            sys.stdout.write(f"\r{Fore.LIGHTCYAN_EX}{frames[i % len(frames)]}{Style.RESET_ALL} {Fore.LIGHTYELLOW_EX}{msg}{Style.RESET_ALL}")
            sys.stdout.flush()
        except Exception:
            pass
        i += 1
        time.sleep(0.08)
    try:
        sys.stdout.write("\r" + " " * (len(msg) + 12) + "\r")
        sys.stdout.flush()
    except Exception:
        pass

async def send_with_animation(client, jid, full_text, media_path, media_type, mime, tag=""):
    spin = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    for i in range(8):
        try:
            sys.stdout.write(f"\r{Fore.LIGHTCYAN_EX}{spin[i % 10]}  SENDING {tag}...{Style.RESET_ALL}")
            sys.stdout.flush()
            await asyncio.sleep(0.04)
        except Exception:
            pass
    try:
        sys.stdout.write("\r" + " " * 60 + "\r")
        sys.stdout.flush()
    except Exception:
        pass
    success = await send_message_raw(client, jid, full_text, media_path, media_type, mime)
    try:
        if success:
            for f in ["●", "◉", "◎", "●"]:
                sys.stdout.write(f"\r{Fore.LIGHTGREEN_EX}✅ DELIVERED {tag} {f}{Style.RESET_ALL}")
                sys.stdout.flush()
                await asyncio.sleep(0.04)
            sys.stdout.write("\r" + " " * 60 + "\r")
            sys.stdout.flush()
        else:
            sys.stdout.write(f"\r{Fore.LIGHTRED_EX}❌ FAILED {tag}{Style.RESET_ALL}\n")
            sys.stdout.flush()
    except Exception:
        pass
    return success

# ============================================================
# 5. INPUT HELPERS (SINGLE CLEAN LINES — NO BOX)
# ============================================================
def ask_phone_for_pairing():
    console.print("[bold bright_yellow]➤ ENTER WHATSAPP NUMBER (COUNTRY CODE + NUMBER): [/bold bright_yellow]", end="")
    while True:
        num = console.input("").strip()
        num = "".join(c for c in num if c.isdigit())
        if len(num) >= 10:
            sline()
            return num
        console.print("[bold red]❌ INVALID. DIGITS ONLY (10+).[/bold red]")
        console.print("[bold bright_yellow]➤ ENTER WHATSAPP NUMBER: [/bold bright_yellow]", end="")

def ask_header_name():
    v = console.input("[bold bright_yellow]➤ HEADER NAME: [/bold bright_yellow]").strip()
    sline()
    return v

def ask_last_name():
    v = console.input("[bold bright_yellow]➤ LAST NAME / FOOTER: [/bold bright_yellow]").strip()
    sline()
    return v

def ask_speed():
    while True:
        v = console.input("[bold bright_yellow]➤ SPEED (SECONDS): [/bold bright_yellow]").strip()
        try:
            s = float(v)
            if s >= 0:
                sline()
                return s
        except Exception:
            pass
        console.print("[bold red]❌ INVALID. ENTER NUMBER >= 0.[/bold red]")

def ask_target_number():
    while True:
        num = console.input("[bold bright_green]➤ TARGET NUMBER: [/bold bright_green]").strip()
        num = "".join(c for c in num if c.isdigit())
        if len(num) >= 10:
            sline()
            return num
        console.print("[bold red]❌ INVALID. DIGITS ONLY (10+).[/bold red]")

# ============================================================
# 6. FILE PICKER
# ============================================================
def normalize_android_path(path):
    try:
        p = path.strip().strip('"').strip("'")
        if not p:
            return p
        if p.startswith("storage/"):
            p = "/" + p
        if p.startswith("/storage/emulated/O/"):
            p = "/storage/emulated/0/" + p[len("/storage/emulated/O/"):]
        elif p.startswith("/storage/emulated/o/"):
            p = "/storage/emulated/0/" + p[len("/storage/emulated/o/"):]
        return p
    except Exception:
        return path

def detect_file_type(path):
    ext = os.path.splitext(path)[1].lower()
    try:
        with open(path, "rb") as f:
            head = f.read(32)
    except Exception:
        head = b""

    try:
        if head.startswith(b"\xff\xd8\xff") or head.startswith(b"\x89PNG") or head.startswith(b"GIF8") or (head.startswith(b"RIFF") and b"WEBP" in head[:16]):
            return "image", ".jpg" if head.startswith(b"\xff\xd8") else ".png"
        if head.startswith(b"%PDF"):
            return "document", ".pdf"
        if head.startswith(b"PK\x03\x04"):
            return "document", ext or ".zip"
        if head.startswith(b"OggS"):
            return "audio", ".ogg"
        if head.startswith(b"ID3") or head.startswith(b"\xff\xfb") or head.startswith(b"\xff\xf3"):
            return "audio", ".mp3"
        if len(head) > 12 and head[4:8] == b"ftyp":
            brand = head[8:12]
            if brand in [b"isom", b"mp42", b"avc1", b"3gp4", b"3gp5", b"mp41"]:
                return "video", ".mp4"
            return "audio", ".m4a"
        if head.startswith(b"\x1a\x45\xdf\xa3"):
            return "video", ".mkv"
    except Exception:
        pass

    if ext in [".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"]:
        return "image", ext
    if ext in [".mp4", ".mkv", ".mov", ".avi", ".3gp", ".webm"]:
        return "video", ext
    if ext in [".mp3", ".ogg", ".opus", ".wav", ".m4a", ".aac", ".flac"]:
        return "audio", ext
    if ext in [".txt", ".text", ".csv", ".log"]:
        return "text", ext

    try:
        with open(path, "r", encoding="utf-8") as f:
            sample = f.read(4096)
        if sample and sum(1 for c in sample if c.isprintable() or c in "\n\r\t") / len(sample) > 0.85:
            return "text", ".txt"
    except Exception:
        pass
    return "document", ext or ".bin"

def browse_files_in_termux(start_dir=None):
    candidates = [start_dir, "/storage/emulated/0",
                  os.path.expanduser("~/storage/downloads"), "/sdcard/Download",
                  "/sdcard/WhatsApp/Media/WhatsApp Images",
                  "/sdcard/WhatsApp/Media/WhatsApp Documents",
                  "/sdcard/Pictures", "/sdcard/Movies", os.path.expanduser("~")]
    cur = next((c for c in candidates if c and os.path.isdir(c)), os.getcwd())

    while True:
        lines_printed = 0
        lines_printed += capture_and_print(f"[bold bright_cyan]📂 BROWSER: {cur}[/bold bright_cyan]")
        try:
            entries = sorted(os.listdir(cur))
        except Exception:
            entries = []
        dirs = [e for e in entries if os.path.isdir(os.path.join(cur, e)) and not e.startswith(".")]
        files = [e for e in entries if os.path.isfile(os.path.join(cur, e)) and not e.startswith(".")]
        rows, items = [], []
        if cur != "/":
            rows.append(("0", "..", "UP"))
            items.append(("dir", os.path.dirname(cur)))
        for d in dirs[:30]:
            rows.append((str(len(items)), d[:28], "FOLDER"))
            items.append(("dir", os.path.join(cur, d)))
        for fn in files[:40]:
            full = os.path.join(cur, fn)
            try:
                sz = os.path.getsize(full)
            except Exception:
                sz = 0
            rows.append((str(len(items)), fn[:28], f"{sz // 1024} KB"))
            items.append(("file", full))
        if not rows:
            lines_printed += capture_and_print("[bold yellow]⚠ FOLDER EMPTY.[/bold yellow]")
            lines_printed += capture_and_print(f"[dim bright_cyan]{LINE}[/dim bright_cyan]")
            nxt = normalize_android_path(console.input("[bold yellow]➤ PATH (OR 'q'): [/bold yellow]"))
            clear_last_lines(lines_printed + 1)
            if nxt.lower() == "q":
                return None
            if os.path.isdir(nxt):
                cur = nxt
            continue

        lines_printed += capture_and_print(make_table("📁 CHOOSE FILE",
                                 [("#", "dim"), ("NAME", "bright_cyan"), ("TYPE/SIZE", "bright_green")], rows))
        lines_printed += capture_and_print(f"[dim bright_cyan]{LINE}[/dim bright_cyan]")
        sel = console.input("[bold bright_green]➤ SELECT # (OR 'q'): [/bold bright_green]").strip()

        # ✅ File select karte hi NAME / TYPE-SIZE box clear
        clear_last_lines(lines_printed + 1)

        if sel.lower() == "q":
            return None
        if sel.isdigit():
            idx = int(sel)
            if 0 <= idx < len(items):
                kind, path = items[idx]
                if kind == "dir":
                    cur = path
                else:
                    return path

def _android_picker():
    if not (os.path.exists("/data/data/com.termux") and shutil.which("termux-storage-get")):
        console.print("[bold yellow]⚠ ANDROID PICKER NOT AVAILABLE.[/bold yellow]")
        return None
    temp_path = os.path.join(os.getcwd(), f"picked_{int(time.time())}.bin")
    try:
        console.print("[dim]📱 OPENING ANDROID PICKER...[/dim]")
        proc = subprocess.run(["termux-storage-get", temp_path], timeout=180)
        if proc.returncode == 0 and os.path.isfile(temp_path) and os.path.getsize(temp_path) > 0:
            ftype, ext = detect_file_type(temp_path)
            new_path = os.path.join(os.getcwd(), f"picked_{int(time.time())}{ext}")
            try:
                os.rename(temp_path, new_path)
            except Exception:
                new_path = temp_path
            return new_path
        console.print("[bold yellow]⚠ NO FILE SELECTED.[/bold yellow]")
    except Exception:
        pass
    return None

def pick_file_termux(desc="ENTER MESSAGE FILE"):
    while True:
        console.print(f"[bold bright_yellow]📂 {desc.upper()}[/bold bright_yellow]")
        console.print(f"[dim bright_cyan]DEFAULT: {DEFAULT_EMOJI_FILE}[/dim bright_cyan]")
        raw = console.input("[bold bright_green]➤ FILE (ENTER=DEFAULT, P=PICKER, B=BROWSER): [/bold bright_green]").strip()

        path = None
        mode = "direct"

        if raw == "":
            if os.path.isfile(DEFAULT_EMOJI_FILE):
                path = DEFAULT_EMOJI_FILE
        elif raw.lower() == "p":
            mode = "picker"
            path = _android_picker()
        elif raw.lower() == "b":
            mode = "browser"
            path = browse_files_in_termux()
        else:
            norm = normalize_android_path(raw)
            if os.path.isfile(norm):
                path = norm

        if path and os.path.isfile(path):
            if mode == "direct":
                clear_last_lines(3)
            ftype, _ = detect_file_type(path)
            type_labels = {
                "text": "TXT.", "image": "IMAGE", "video": "VIDEO",
                "audio": "AUDIO", "document": "DOC"
            }
            label = type_labels.get(ftype, ftype.upper())
            console.print(f"[bold bright_green]✅ {label} FILE UPLOAD SUCCESSFUL[/bold bright_green]")
            sline()
            return path

        if mode == "direct":
            clear_last_lines(3)
        console.print("[bold bright_red]❌ FILE NOT FOUND. TRY AGAIN.[/bold bright_red]")

def load_message_payload():
    path = pick_file_termux("ENTER MESSAGE FILE")
    if not path:
        return {'lines': [], 'body': '', 'path': None, 'type': None, 'mime': None, 'filename': None}

    ftype, _ = detect_file_type(path)

    if ftype == "text":
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            lines = [l.strip() for l in content.splitlines() if l.strip()]
            if not lines:
                lines = [content.strip()] if content.strip() else ["(EMPTY FILE)"]
            console.print(f"[dim bright_cyan]📄 {len(lines)} LINES LOADED[/dim bright_cyan]")
            sline()
            return {'lines': lines, 'body': '', 'path': None, 'type': 'text',
                    'mime': None, 'filename': os.path.basename(path)}
        except Exception as e:
            console.print(f"[bold bright_red]❌ CANNOT READ TEXT: {e}[/bold bright_red]")
            return {'lines': [], 'body': '', 'path': None, 'type': None, 'mime': None, 'filename': None}

    mime = mimetypes.guess_type(path)[0]
    if not mime:
        mime = {"image": "image/jpeg", "video": "video/mp4", "audio": "audio/mpeg"}.get(ftype, "application/octet-stream")

    return {'lines': [], 'body': '', 'path': path, 'type': ftype,
            'mime': mime, 'filename': os.path.basename(path)}

# ============================================================
# 7. GROUP EXTRACTION
# ============================================================
def parse_group_obj(g, fallback_id=None):
    try:
        gid = gname = None
        if isinstance(g, dict):
            gid = g.get("id") or g.get("jid") or g.get("group_id") or fallback_id
            gname = g.get("subject") or g.get("name") or g.get("title") or g.get("notify")
        else:
            gid = getattr(g, "id", None) or getattr(g, "jid", None) or getattr(g, "group_id", None) or fallback_id
            gname = getattr(g, "subject", None) or getattr(g, "name", None) or getattr(g, "title", None)
        if gid and "@g.us" in str(gid):
            return str(gid), str(gname or gid)
    except Exception:
        pass
    return None, None

def extract_groups_from_client(client):
    groups = {}

    def add_raw(obj, fallback_id=None):
        try:
            if obj is None:
                return
            if isinstance(obj, dict):
                if any(k in obj for k in ("id", "jid", "subject", "name")):
                    gid, gname = parse_group_obj(obj, fallback_id)
                    if gid:
                        groups[gid] = {"id": gid, "name": gname}
                else:
                    for k, v in obj.items():
                        gid, gname = parse_group_obj(v, fallback_id=k)
                        if gid:
                            groups[gid] = {"id": gid, "name": gname}
            elif isinstance(obj, (list, tuple, set)):
                for item in obj:
                    add_raw(item)
            else:
                gid, gname = parse_group_obj(obj, fallback_id=fallback_id)
                if gid:
                    groups[gid] = {"id": gid, "name": gname}
        except Exception:
            pass

    for attr in ["groups", "chats", "store", "metadata", "contacts", "state"]:
        try:
            val = getattr(client, attr, None)
            if val is not None:
                add_raw(val)
                if not isinstance(val, (dict, list, str, bytes)):
                    for sub in dir(val):
                        if any(w in sub.lower() for w in ("group", "chat", "contact")):
                            try:
                                add_raw(getattr(val, sub, None))
                            except Exception:
                                pass
                elif isinstance(val, dict):
                    for sub in ["chats", "groups", "contacts"]:
                        if sub in val:
                            add_raw(val[sub])
        except Exception:
            pass
    return list(groups.values())

# ============================================================
# 8. USER PROFILE NAME EXTRACTOR
# ============================================================
def extract_connected_user_profile(client):
    """Return (name, number) from client or saved creds.json."""
    name = ""
    number = ""

    def parse_me(obj):
        nonlocal name, number
        try:
            if not obj:
                return
            if isinstance(obj, dict):
                name = name or obj.get("name") or obj.get("verifiedName") or obj.get("notify") or ""
                jid = obj.get("id") or obj.get("jid") or ""
                if jid:
                    number = number or str(jid).split("@")[0].split(":")[0]
            else:
                name = name or getattr(obj, "name", "") or getattr(obj, "verifiedName", "") or ""
                jid = getattr(obj, "id", "") or getattr(obj, "jid", "")
                if jid:
                    number = number or str(jid).split("@")[0].split(":")[0]
        except Exception:
            pass

    try:
        for attr in ["user", "me", "profile", "account"]:
            parse_me(getattr(client, attr, None))
        creds = getattr(client, "creds", None)
        if creds:
            parse_me(getattr(creds, "me", None))
            if isinstance(creds, dict):
                parse_me(creds.get("me"))
    except Exception:
        pass

    # Fallback: read creds.json
    try:
        if os.path.isfile(CREDS_PATH):
            with open(CREDS_PATH, "r", encoding="utf-8", errors="ignore") as f:
                data = json.load(f)
            me = data.get("me") or {}
            if isinstance(me, dict):
                parse_me(me)
    except Exception:
        pass

    return name.strip(), number.strip()

# ============================================================
# 9. PAIRING / CONNECTION / RECONNECT
# ============================================================
async def connect_whatsapp(phone_number=None, silent_logs=False):
    from pyleys import Devices, SocketConfig, make_wa_client

    os.makedirs(AUTH_DIR, exist_ok=True)
    already_paired = os.path.isfile(CREDS_PATH)

    if not silent_logs:
        console.print("[bold bright_cyan]🔗 CONNECTING TO WHATSAPP...[/bold bright_cyan]")
        sline()

    client = await make_wa_client(
        auth_folder=AUTH_DIR,
        config=SocketConfig(browser=Devices.mac_os.chrome(), country_code="IN"),
    )

    paired = asyncio.Event()
    live_groups = {}
    code_lock = asyncio.Lock()
    code_sent = False

    def add_live_groups(items):
        try:
            if not items:
                return
            if isinstance(items, dict):
                items = list(items.values())
            for g in items:
                gid, gname = parse_group_obj(g)
                if gid:
                    live_groups[gid] = {"id": gid, "name": gname}
        except Exception:
            pass

    for ev_name in ["groups.upsert", "groups.update", "groups.replace", "chats.set",
                    "chats.upsert", "messaging-history.set"]:
        try:
            client.on(ev_name, lambda data: add_live_groups(data))
        except Exception:
            pass

    async def request_code_once():
        nonlocal code_sent
        try:
            async with code_lock:
                if code_sent or already_paired or not phone_number:
                    return
                code_sent = True
                try:
                    if not silent_logs:
                        console.print("[bold bright_yellow]⏳ REQUESTING PAIRING CODE...[/bold bright_yellow]")
                    code = await client.request_pairing_code(phone_number)
                    if code and str(code).lower() != "none":
                        console.print(f"[bold bright_green]✅ PAIRING CODE:[/bold bright_green] [bold white on blue]  {str(code).upper()}  [/bold white on blue]")
                    else:
                        if not silent_logs:
                            console.print("[bold red]❌ CODE WAS NONE. RETRYING...[/bold red]")
                        code_sent = False
                except Exception:
                    code_sent = False
        except Exception:
            pass

    async def on_update(update):
        try:
            conn = getattr(update, "connection", None)
            if not silent_logs and conn:
                console.print(f"🔗 CONNECTION: [bold bright_cyan]{str(conn).upper()}[/bold bright_cyan]")
            if conn == "open":
                if not silent_logs:
                    console.print("[bold bright_green]✅ YOUR WHATSAPP CONNECT SUCCESSFUL[/bold bright_green]")
                paired.set()
            qr = getattr(update, "qr", None)
            if qr and not already_paired and not code_sent:
                await request_code_once()
        except Exception:
            pass

    try:
        client.on("connection.update", on_update)
    except Exception:
        pass

    try:
        await client.connect()
    except Exception:
        return None, {}, "", ""

    if not already_paired and phone_number and not code_sent:
        await asyncio.sleep(2.5)
        await request_code_once()

    try:
        await asyncio.wait_for(paired.wait(), timeout=180 if not already_paired else 35)
    except asyncio.TimeoutError:
        if not silent_logs:
            console.print("[bold red]❌ CONNECTION TIMED OUT / NOT PAIRED.[/bold red]")
        return None, {}, "", ""
    except Exception:
        return None, {}, "", ""

    await asyncio.sleep(1.2)
    name, number = extract_connected_user_profile(client)
    return client, live_groups, name, number

async def close_client_safe(client):
    if not client:
        return
    try:
        for meth in ("end", "close", "disconnect", "logout"):
            fn = getattr(client, meth, None)
            if callable(fn):
                try:
                    res = fn()
                    if asyncio.iscoroutine(res):
                        await asyncio.wait_for(res, timeout=5)
                    return
                except Exception:
                    pass
    except Exception:
        pass

# ============================================================
# 10. GROUP FETCH
# ============================================================
async def fetch_groups_smart(client, live_groups):
    groups = dict(live_groups)
    for attr in dir(client):
        low = attr.lower()
        if "group" in low and any(k in low for k in ("fetch", "get", "all", "participating", "list")):
            fn = getattr(client, attr, None)
            if callable(fn):
                try:
                    res = fn()
                    if asyncio.iscoroutine(res):
                        res = await asyncio.wait_for(res, timeout=12)
                    if res:
                        if isinstance(res, dict):
                            for k, v in res.items():
                                gid, gname = parse_group_obj(v, fallback_id=k)
                                if gid:
                                    groups[gid] = {"id": gid, "name": gname}
                        elif isinstance(res, list):
                            for v in res:
                                gid, gname = parse_group_obj(v)
                                if gid:
                                    groups[gid] = {"id": gid, "name": gname}
                        if groups:
                            return list(groups.values())
                except Exception:
                    pass
    for g in extract_groups_from_client(client):
        groups[g["id"]] = g
    if groups:
        return list(groups.values())
    try:
        await asyncio.sleep(4)
    except Exception:
        pass
    for g in extract_groups_from_client(client):
        groups[g["id"]] = g
    return list(groups.values())

# ============================================================
# 11. CORE SEND + CAPTION
# ============================================================
def build_caption(header, body, last):
    parts = [p for p in (header, body, last) if p]
    return " ".join(parts)

async def send_message_raw(client, jid, full_text, media_path, media_type, mime):
    try:
        if not client:
            return False
        if media_path and media_type and os.path.isfile(media_path):
            with open(media_path, "rb") as f:
                data = f.read()
            payload = {media_type: data}
            if media_type != "audio" and full_text:
                payload["caption"] = full_text
            if media_type == "document":
                payload["fileName"] = os.path.basename(media_path)
                payload["mimetype"] = mime or "application/octet-stream"
            elif mime:
                payload["mimetype"] = mime
            try:
                await client.send_message(jid, payload)
            except Exception:
                if hasattr(client, "sendMessage"):
                    await client.sendMessage(jid, payload)
                else:
                    raise
            if media_type == "audio" and full_text:
                try:
                    await client.send_message(jid, {"text": full_text})
                except Exception:
                    pass
        else:
            try:
                await client.send_message(jid, {"text": full_text})
            except Exception:
                if hasattr(client, "sendMessage"):
                    await client.sendMessage(jid, {"text": full_text})
                else:
                    raise
        return True
    except Exception:
        return False

# ============================================================
# 12. INFINITE SEND LOOP
# ============================================================
async def send_payload_once(client, jid, target_name, header, payload, last, speed):
    lines = payload.get('lines', [])
    if lines:
        line_idx = 0
        count = 0
        failed = 0
        try:
            while True:
                current_body = lines[line_idx % len(lines)]
                line_idx += 1
                count += 1
                full_text = build_caption(header, current_body, last)
                preview = current_body.replace('\n', ' ')[:40]

                console.print(f"[bold bright_yellow]📤 SENDING #{count} → {target_name}[/bold bright_yellow]")
                console.print(f"[bright_cyan]   {header or '-'} | {preview} | {last or '-'}[/bright_cyan]")

                success = await send_with_animation(client, jid, full_text, None, None, None, f"#{count}")
                if success:
                    console.print(f"[bold bright_green]✅ #{count} DELIVERED[/bold bright_green]")
                else:
                    failed += 1
                    console.print(f"[bold bright_red]❌ #{count} FAILED[/bold bright_red]")

                console.print(f"[dim bright_cyan]📊 SENT: {count - failed} | FAILED: {failed} | TOTAL: {count}[/dim bright_cyan]")
                sline()

                if speed > 0:
                    await asyncio.sleep(speed)
        except (KeyboardInterrupt, asyncio.CancelledError):
            print()
            dline()
            console.print(f"[bold bright_yellow]⏹ STOPPED | SENT: {count - failed} | FAILED: {failed} | TOTAL: {count}[/bold bright_yellow]")
            dline()
    else:
        full_text = build_caption(header, '', last)
        console.print(f"[bold bright_yellow]📤 SENDING MEDIA → {target_name}[/bold bright_yellow]")
        success = await send_with_animation(client, jid, full_text,
                                            payload.get('path'), payload.get('type'), payload.get('mime'), "MEDIA")
        if success:
            console.print("[bold bright_green]✅ MEDIA DELIVERED[/bold bright_green]")
        else:
            console.print("[bold bright_red]❌ MEDIA FAILED[/bold bright_red]")
        sline()

# ============================================================
# 13. STYLISH MAIN MENU — 4 OPTIONS
# ============================================================
def build_stylish_menu():
    return (
        "\n"
        "[bold bright_magenta]  ⚡ NADEEM WHATSAPP SENDER ⚡[/bold bright_magenta]\n"
        "\n"
        "[bright_cyan]  ┌─────────────────────────────────────────[/bright_cyan]\n"
        "[bright_cyan]  │[/bright_cyan] [bold bright_green]1.[/bold bright_green] [bold bright_white]🔑  PAIRING CODE[/bold bright_white]\n"
        "[bright_cyan]  │[/bright_cyan] [bold bright_green]2.[/bold bright_green] [bold bright_white]📤  TARGET NUMBER[/bold bright_white]\n"
        "[bright_cyan]  │[/bright_cyan] [bold bright_green]3.[/bold bright_green] [bold bright_white]👥  TARGET GROUP[/bold bright_white]\n"
        "[bright_cyan]  │[/bright_cyan] [bold bright_green]4.[/bold bright_green] [bold bright_white]🔄  RECONNECT (SAVED LOGIN)[/bold bright_white]\n"
        "[bright_cyan]  └─────────────────────────────────────────[/bright_cyan]\n"
        "\n"
        "[dim bright_yellow]  💡 Type 'q' or Ctrl+C to exit[/dim bright_yellow]\n"
    )

# ============================================================
# 14. MAIN APP STATE + MENU LOOP
# ============================================================
async def main():
    show_logo()
    loading_bar("INITIALIZING NADEEM SYSTEM", 0.7)

    state = {
        "client": None,
        "live_groups": {},
        "user_name": "",
        "user_number": "",
    }

    while True:
        clean_screen_top(state["user_name"], state["user_number"])

        menu_lines = capture_and_print(
            Panel(build_stylish_menu(),
                  border_style="bright_magenta",
                  title="[bold bright_yellow]⚡ MAIN MENU ⚡[/bold bright_yellow]",
                  padding=(1, 2), expand=False)
        )
        sline()
        choice = console.input("[bold bright_green]➤ SELECT OPTION: [/bold bright_green]").strip().lower()

        # ✅ Main Menu box select karte hi clear
        clear_last_lines(menu_lines + 2)

        # ----------------------------------------------------
        # 1. PAIRING CODE
        # ----------------------------------------------------
        if choice == "1":
            phone = ask_phone_for_pairing()
            # close old client if any
            if state["client"]:
                await close_client_safe(state["client"])
                state["client"] = None

            client, live_groups, uname, unum = await connect_whatsapp(phone_number=phone, silent_logs=False)
            if client:
                state["client"] = client
                state["live_groups"] = live_groups
                state["user_name"] = uname
                state["user_number"] = unum or phone
                # ✅ Connect hone ke baad saare connection/task lines display se clear
                await asyncio.sleep(0.8)
                clean_screen_top(state["user_name"], state["user_number"])
                console.print("[bold bright_green]✅ YOUR WHATSAPP CONNECT SUCCESSFUL[/bold bright_green]")
                sline()
            else:
                console.print("[bold bright_red]❌ PAIRING FAILED / TIMEOUT.[/bold bright_red]")
                sline()

        # ----------------------------------------------------
        # 2. TARGET NUMBER
        # ----------------------------------------------------
        elif choice == "2":
            if not state["client"]:
                # Auto try reconnect if saved session exists
                if os.path.isfile(CREDS_PATH):
                    console.print("[dim bright_yellow]🔄 AUTO-CONNECTING SAVED SESSION...[/dim bright_yellow]")
                    client, live_groups, uname, unum = await connect_whatsapp(phone_number=None, silent_logs=True)
                    if client:
                        state["client"] = client
                        state["live_groups"] = live_groups
                        state["user_name"] = uname
                        state["user_number"] = unum
                        clean_screen_top(state["user_name"], state["user_number"])
                    else:
                        console.print("[bold red]❌ NOT CONNECTED. PEHLE OPTION 1 SE PAIR KAREIN.[/bold red]")
                        sline()
                        continue
                else:
                    console.print("[bold red]❌ NOT PAIRED. PEHLE OPTION 1 (PAIRING CODE) SELECT KAREIN.[/bold red]")
                    sline()
                    continue

            target = ask_target_number()
            header = ask_header_name()
            payload = load_message_payload()
            speed = ask_speed()
            last = ask_last_name()
            jid = f"{target}@s.whatsapp.net"
            await send_payload_once(state["client"], jid, target, header, payload, last, speed)

        # ----------------------------------------------------
        # 3. TARGET GROUP
        # ----------------------------------------------------
        elif choice == "3":
            if not state["client"]:
                if os.path.isfile(CREDS_PATH):
                    console.print("[dim bright_yellow]🔄 AUTO-CONNECTING SAVED SESSION...[/dim bright_yellow]")
                    client, live_groups, uname, unum = await connect_whatsapp(phone_number=None, silent_logs=True)
                    if client:
                        state["client"] = client
                        state["live_groups"] = live_groups
                        state["user_name"] = uname
                        state["user_number"] = unum
                        clean_screen_top(state["user_name"], state["user_number"])
                    else:
                        console.print("[bold red]❌ NOT CONNECTED. PEHLE OPTION 1 SE PAIR KAREIN.[/bold red]")
                        sline()
                        continue
                else:
                    console.print("[bold red]❌ NOT PAIRED. PEHLE OPTION 1 (PAIRING CODE) SELECT KAREIN.[/bold red]")
                    sline()
                    continue

            console.print("[dim bright_cyan]⏳ FETCHING ALL WHATSAPP GROUPS...[/dim bright_cyan]")
            neon_spinner("LOADING GROUPS", 1.0)
            groups = await fetch_groups_smart(state["client"], state["live_groups"])
            if not groups:
                console.print("[bold red]❌ NO GROUPS FOUND.[/bold red]")
                sline()
                continue

            rows = [(str(i), g["name"][:24], g["id"][:28]) for i, g in enumerate(groups, 1)]
            table_lines = capture_and_print(
                make_table("YOUR WHATSAPP GROUPS",
                           [("#", "dim"), ("GROUP NAME", "bright_cyan"), ("GROUP UID", "bright_green")], rows)
            )
            sline()

            selected = None
            while not selected:
                sel = console.input("[bold bright_green]➤ SELECT GROUP # OR UID: [/bold bright_green]").strip()
                # ✅ Group select karte hi YOUR WHATSAPP GROUPS box clear
                clear_last_lines(table_lines + 2 + 1)

                if sel.isdigit():
                    idx = int(sel)
                    if 1 <= idx <= len(groups):
                        selected = groups[idx - 1]
                        break
                for g in groups:
                    if sel == g["id"] or sel in g["id"]:
                        selected = g
                        break
                if not selected:
                    console.print("[bold bright_red]❌ INVALID SELECTION.[/bold bright_red]")
                    # Re-print table if invalid so user can choose again
                    table_lines = capture_and_print(
                        make_table("YOUR WHATSAPP GROUPS",
                                   [("#", "dim"), ("GROUP NAME", "bright_cyan"), ("GROUP UID", "bright_green")], rows)
                    )
                    sline()

            console.print(f"[bold bright_green]✅ GROUP: {selected['name']}[/bold bright_green]")
            sline()
            header = ask_header_name()
            payload = load_message_payload()
            speed = ask_speed()
            last = ask_last_name()
            await send_payload_once(state["client"], selected["id"], selected["name"], header, payload, last, speed)

        # ----------------------------------------------------
        # 4. RECONNECT (AUTO LOGIN SAVED SESSION + NAME SHOW)
        # ----------------------------------------------------
        elif choice == "4":
            if not os.path.isfile(CREDS_PATH):
                console.print("[bold red]❌ NO SAVED SESSION FOUND. PEHLE OPTION 1 SE PAIR KAREIN.[/bold red]")
                sline()
                continue

            if state["client"]:
                await close_client_safe(state["client"])
                state["client"] = None

            console.print("[dim bright_yellow]🔄 RECONNECTING SAVED SESSION...[/dim bright_yellow]")
            client, live_groups, uname, unum = await connect_whatsapp(phone_number=None, silent_logs=True)
            if client:
                state["client"] = client
                state["live_groups"] = live_groups
                state["user_name"] = uname
                state["user_number"] = unum
                # ✅ Connection logs clear, sirf clean profile + menu dikhe
                clean_screen_top(state["user_name"], state["user_number"])
                console.print(f"[bold bright_green]✅ RECONNECTED: {uname or 'WHATSAPP USER'} ({unum or 'SAVED'})[/bold bright_green]")
                sline()
            else:
                console.print("[bold red]❌ RECONNECT FAILED (SESSION EXPIRED). OPTION 1 SE PAIR KAREIN.[/bold red]")
                sline()

        # ----------------------------------------------------
        # QUIT
        # ----------------------------------------------------
        elif choice in ("q", "0", "exit"):
            await close_client_safe(state["client"])
            console.print("[bold bright_yellow]👋 EXITING... GOODBYE NADEEM![/bold bright_yellow]")
            dline()
            break

        else:
            console.print("[bold bright_red]❌ INVALID OPTION. CHOOSE 1-4 (OR 'q' TO EXIT).[/bold bright_red]")
            sline()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[bold bright_red]⏹ STOPPED BY USER.[/bold bright_red]")
    except Exception:
        pass
