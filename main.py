#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NADEEM WHATSAPP PAIRING & BULK SENDER — ULTIMATE EDITION v9.8
NEW IN THIS VERSION:
  🔐 FULL APPROVAL SYSTEM (15-DIGIT UNIQUE KEY)
  📤 APPROVAL REQUEST SENT TO ADMIN WHATSAPP (7209101285)
  👤 APPROVAL KEY WITH NAME
  🛡️ ADMIN PANEL (--admin flag)
  ➕ ADD / ➖ REMOVE / 📋 CHECK ALL APPROVALS
  ⏳ PENDING REQUEST MANAGEMENT
"""

import subprocess, sys, os, time, asyncio, mimetypes, shutil, random, uuid, inspect, re, json

# ============================================================
# 1. AUTO-INSTALL
# ============================================================
DEFAULT_COUNTRY_CODE = "91"

# ============================================================
# 🔐 APPROVAL SYSTEM CONFIG
# ============================================================
APPROVAL_FILE = "./nadeem_approval.json"
ADMIN_FILE = "./nadeem_admin.json"
ADMIN_PHONE = "917209101285"
ADMIN_SHORT = "7209101285"
ADMIN_NAME = "NADEEM BROTHER"
ADMIN_AUTH_DIR = "./nadeem_admin_auth"
USER_AUTH_DIR = "./nadeem_auth"

def is_admin_mode():
    return "--admin" in sys.argv

def run(cmd):
    try:
        return subprocess.run(cmd, shell=True, capture_output=True, text=True)
    except Exception:
        return None

def setup_env():
    print("📦 SETTING UP TERMUX ENVIRONMENT...")
    try:
        if os.path.exists("/data/data/com.termux"):
            run("pkg update -y && pkg install -y python python-pip rust binutils clang openssl libffi python-cryptography termux-api file")
            if not os.path.exists(os.path.expanduser("~/storage")):
                run("termux-setup-storage")
        run(f"{sys.executable} -m pip install pyleys --no-deps --quiet --break-system-packages")
        for pkg in ["websockets", "protobuf", "rich", "colorama"]:
            run(f"{sys.executable} -m pip install {pkg} --quiet --break-system-packages")
    except Exception:
        pass
    print("✅ ENVIRONMENT READY.\n")

try:
    import pyleys
except ImportError:
    setup_env()

# ============================================================
# 2. IMPORTS
# ============================================================
from rich.console import Console, Group
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.panel import Panel
from rich.text import Text
from rich.align import Align
from rich.table import Table
from rich import box
from colorama import Fore, Style, init

init(autoreset=True)

try:
    TERM_W = shutil.get_terminal_size((54, 24)).columns
except Exception:
    TERM_W = 54

BOX_WIDTH = max(50, TERM_W - 1)
console = Console(width=TERM_W)

LINE = "─" * BOX_WIDTH
DLINE = "═" * BOX_WIDTH
DEFAULT_EMOJI_FILE = "/storage/emulated/0/TESTING EMOJI FILE.txt"

def sline():
    try:
        console.print(f"[dim bright_cyan]{LINE}[/dim bright_cyan]", soft_wrap=True)
    except Exception:
        pass

def dline():
    try:
        console.print(f"[bold bright_magenta]{DLINE}[/bold bright_magenta]", soft_wrap=True)
    except Exception:
        pass

def make_panel(content, border_style="bright_cyan", title=None, width=None):
    return Panel(content,
                 title=f"[bold bright_yellow]{title.upper()}[/bold bright_yellow]" if title else None,
                 border_style=border_style, width=width or BOX_WIDTH,
                 padding=(1, 2), expand=False)

def make_table(title, columns, rows, width=None):
    table = Table(title=f"[bold bright_yellow]{title.upper()}[/bold bright_yellow]" if title else None,
                  show_header=True, header_style="bold bright_magenta",
                  box=box.SQUARE,
                  border_style="bright_cyan", width=width or BOX_WIDTH, expand=False)
    for col_name, style in columns:
        table.add_column(str(col_name).upper(), style=style, overflow="fold")
    for row in rows:
        table.add_row(*[str(x).upper() if isinstance(x, str) else x for x in row])
    return table

def clear_last_lines(n):
    try:
        if n > 0:
            sys.stdout.write(f"\033[{n}F")
            sys.stdout.write("\033[J")
            sys.stdout.flush()
    except Exception:
        pass

def clear_screen():
    try:
        os.system("clear")
    except Exception:
        pass

def capture_and_print(renderable):
    try:
        with console.capture() as cap:
            console.print(renderable, soft_wrap=True)
        out = cap.get()
        sys.stdout.write(out)
        sys.stdout.flush()
        return max(1, out.count("\n"))
    except Exception:
        return 1

# ============================================================
# 🔐 APPROVAL STORAGE FUNCTIONS
# ============================================================
def load_approval():
    try:
        if os.path.isfile(APPROVAL_FILE):
            with open(APPROVAL_FILE, "r") as f:
                return json.load(f)
    except Exception:
        pass
    return {"my_key": None, "my_name": None, "approved": False,
            "status": "none", "requested_at": 0}

def save_approval(data):
    try:
        with open(APPROVAL_FILE, "w") as f:
            json.dump(data, f, indent=2)
    except Exception:
        pass

def load_admin():
    try:
        if os.path.isfile(ADMIN_FILE):
            with open(ADMIN_FILE, "r") as f:
                return json.load(f)
    except Exception:
        pass
    return {"keys": {}, "pending": {}, "approved_requests": {}}

def save_admin(data):
    try:
        with open(ADMIN_FILE, "w") as f:
            json.dump(data, f, indent=2)
    except Exception:
        pass

def validate_key_format(key):
    try:
        return bool(re.fullmatch(r"\d{15}", str(key).strip()))
    except Exception:
        return False

def get_admin_jid():
    return f"{ADMIN_PHONE}@s.whatsapp.net"

# ============================================================
# 3. STYLISH INPUT LINE
# ============================================================
def stylish_input(label, color="bright_green"):
    try:
        lbl = str(label).upper()
        top_border = f"[{color}]╭─[ ⚡ {lbl} ][/{color}]"
        bot_prompt = f"[bold {color}]╰─➤ [/bold {color}]"
        console.print(top_border, soft_wrap=True)
        val = console.input(bot_prompt).strip()
        return val
    except Exception:
        return ""

# ============================================================
# 4. AUTO COUNTRY CODE + MULTI FORMAT PARSER
# ============================================================
def format_phone_number(raw):
    try:
        raw_clean = re.sub(r"\s+", "", str(raw))
        digits = "".join(c for c in raw_clean if c.isdigit())
        if not digits:
            return ""
        if digits.startswith("00"):
            digits = digits[2:]
        if len(digits) == 10:
            digits = DEFAULT_COUNTRY_CODE + digits
        elif len(digits) == 11 and digits.startswith("0"):
            digits = DEFAULT_COUNTRY_CODE + digits[1:]
        elif digits.startswith("0") and len(digits) > 11:
            digits = digits[1:]
            if len(digits) == 10:
                digits = DEFAULT_COUNTRY_CODE + digits
        return digits
    except Exception:
        return ""

def split_number_tokens(raw_str):
    if not raw_str:
        return []
    return [x.strip() for x in re.split(r"[_,;\s|/\-]+", str(raw_str)) if x.strip()]

def parse_multiple_numbers(raw_str):
    tokens = split_number_tokens(raw_str)
    nums = []
    for t in tokens:
        n = format_phone_number(t)
        if len(n) >= 10 and n not in nums:
            nums.append(n)
    return nums

# ============================================================
# 5. STYLISH SPLASH SCREEN & LOGO
# ============================================================
NADEEM_LOGO = [
    r" _            _______              ______       _______              _______      _______ ",
    r"( (    /|    (  ___  )            (  __  \     (  ____ \            (  ____ \    (       )",
    r"|  \  ( |    | (   ) |            | (  \  )    | (    \/            | (    \/    | () () |",
    r"|   \ | |    | (___) |            | |   ) |    | (__                | (__        | || || |",
    r"| (\ \) |    |  ___  |            | |   | |    |  __)               |  __)       | |(_)| |",
    r"| | \   |    | (   ) |            | |   ) |    | (                  | (          | |   | |",
    r"| )  \  |    | )   ( |            | (__/  )    | (____/\            | (____/\    | )   ( |",
    r"|/    )_)    |/     \|            (______/     (_______/            (_______/    |/     \|",
]

RAINBOW = [
    Fore.RED, Fore.YELLOW, Fore.GREEN, Fore.CYAN,
    Fore.BLUE, Fore.MAGENTA, Fore.LIGHTRED_EX, Fore.LIGHTCYAN_EX,
]

def show_stylish_splash():
    clear_screen()
    print()
    try:
        console.print(Align.center(Text("✦ ═══════════════════════════════════════════ ✦", style="bold bright_magenta")))
        console.print(Align.center(Text("🚀 INITIALIZING NADEEM ULTRA ENGINE v9.8 🔐 🚀", style="bold bright_cyan")))
        console.print(Align.center(Text("✦ ═══════════════════════════════════════════ ✦", style="bold bright_magenta")))
    except Exception:
        pass
    print()

    for line, color in zip(NADEEM_LOGO, RAINBOW):
        sys.stdout.write(color + Style.BRIGHT + line + Style.RESET_ALL + "\n")
        sys.stdout.flush()
        time.sleep(0.03)

    print()
    try:
        console.print(Align.center(Text("✦ ═══════════════════════════════════════════ ✦", style="bold bright_magenta")))
        console.print(Align.center(Text("⚡ WHATSAPP PAIRING & BULK SENDER ⚡", style="bold bright_magenta")))
        console.print(Align.center(Text("✦ ═══════════════════════════════════════════ ✦", style="bold bright_magenta")))
        console.print(Align.center(Text("🔐 APPROVAL SYSTEM • @ALL • BLOCKED BYPASS 🔐", style="bold bright_yellow")))
    except Exception:
        pass
    dline()

    frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    try:
        for i in range(18):
            pct = int((i + 1) / 18 * 100)
            bar_len = 24
            filled = int(bar_len * pct / 100)
            bar = "█" * filled + "░" * (bar_len - filled)
            sys.stdout.write(
                f"\r{Fore.LIGHTCYAN_EX}{frames[i % len(frames)]} {Fore.LIGHTYELLOW_EX}LOADING [{bar}] {pct:3d}%{Style.RESET_ALL}"
            )
            sys.stdout.flush()
            time.sleep(0.06)
        sys.stdout.write("\r" + " " * (TERM_W) + "\r")
        sys.stdout.flush()
    except Exception:
        pass

    try:
        console.print(Align.center(Text("✅ SPLASH LOADED — WELCOME TO NADEEM v9.8 ✅", style="bold bright_green")))
    except Exception:
        pass
    dline()
    print()
    time.sleep(0.2)

def show_logo(fast=False):
    clear_screen()
    print()
    for line, color in zip(NADEEM_LOGO, RAINBOW):
        sys.stdout.write(color + Style.BRIGHT + line + Style.RESET_ALL + "\n")
    print()
    try:
        console.print(Align.center(Text("✦ ═══════════════════════════════════════════ ✦", style="bold bright_magenta")))
        console.print(Align.center(Text("⚡ WHATSAPP PAIRING & BULK SENDER ⚡", style="bold bright_magenta")))
        console.print(Align.center(Text("✦ ═══════════════════════════════════════════ ✦", style="bold bright_magenta")))
        console.print(Align.center(Text("🔐 POWERED BY NADEEM — v9.8 🔐", style="bold bright_cyan")))
    except Exception:
        pass
    dline()
    print()

# ============================================================
# 6. ANIMATIONS
# ============================================================
def loading_bar(msg, dur=0.8):
    msg = str(msg).upper()
    try:
        with Progress(SpinnerColumn(style="bright_magenta"),
                      TextColumn("[bold bright_cyan]{task.description}"),
                      BarColumn(bar_width=None, complete_style="bright_green", finished_style="bright_green"),
                      TimeElapsedColumn(), transient=True, console=console) as prog:
            prog.add_task(msg, total=None)
            time.sleep(dur)
        console.print(f"[bold bright_green]✅ {msg} COMPLETE..[/bold bright_green]")
    except Exception:
        pass

def neon_spinner(msg, dur=1.0):
    msg = str(msg).upper()
    frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    end = time.time() + dur
    i = 0
    try:
        while time.time() < end:
            sys.stdout.write(f"\r{Fore.LIGHTCYAN_EX}{frames[i % len(frames)]}{Style.RESET_ALL} {Fore.LIGHTYELLOW_EX}{msg}{Style.RESET_ALL}")
            sys.stdout.flush()
            i += 1
            time.sleep(0.08)
        sys.stdout.write("\r" + " " * (len(msg) + 12) + "\r")
        sys.stdout.flush()
    except Exception:
        pass

async def send_with_animation(client, jid, full_text, media_path, media_type, mime, tag="",
                              mentions=None, mention_all=False, group_participants=None):
    spin = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    tag_u = str(tag).upper()
    try:
        for i in range(4):
            sys.stdout.write(f"\r{Fore.LIGHTGREEN_EX}{spin[i % 10]}  SENDING {tag_u}...{Style.RESET_ALL}")
            sys.stdout.flush()
            await asyncio.sleep(0.03)
        sys.stdout.write("\r" + " " * 60 + "\r")
        sys.stdout.flush()
    except Exception:
        pass

    return await send_message_raw(
        client, jid, full_text, media_path, media_type, mime,
        mentions=mentions, mention_all=mention_all,
        group_participants=group_participants
    )

# ============================================================
# 7. INPUT HELPERS
# ============================================================
def get_phone():
    console.print("[bold bright_yellow]📱 ENTER WHATSAPP NUMBER (COUNTRY CODE OPTIONAL)[/bold bright_yellow]")
    console.print("[dim bright_cyan]EXAMPLE: 7209101285 OR 917209101285 | AUTO: +91[/dim bright_cyan]")
    sline()
    while True:
        raw = stylish_input("NUMBER", color="bright_green")
        num = format_phone_number(raw)
        if len(num) >= 10:
            console.print(f"[dim bright_cyan]📞 FORMATTED: +{num}[/dim bright_cyan]")
            return num
        console.print("[bold red]❌ INVALID NUMBER. DIGITS ONLY (10+).[/bold red]")

def ask_header_name():
    v = stylish_input("HEADER NAME (OPTIONAL)", color="bright_yellow")
    sline()
    return v

def ask_last_name():
    v = stylish_input("LAST NAME / FOOTER (OPTIONAL)", color="bright_yellow")
    sline()
    return v

def ask_speed():
    while True:
        v = stylish_input("SPEED IN SECONDS (E.G. 1.0)", color="bright_yellow")
        try:
            s = float(v)
            if s >= 0:
                sline()
                return s
        except Exception:
            pass
        console.print("[bold red]❌ INVALID SPEED. ENTER NUMBER >= 0.[/bold red]")

def ask_target_numbers():
    console.print("[bold bright_yellow]📱 ENTER TARGET NUMBER(S) — MULTIPLE ALLOWED[/bold bright_yellow]")
    console.print("[dim bright_cyan]USE _ / - , OR SPACE BETWEEN NUMBERS[/dim bright_cyan]")
    sline()
    while True:
        raw = stylish_input("TARGET NUMBER(S)", color="bright_green")
        nums = parse_multiple_numbers(raw)
        if nums:
            console.print(f"[dim bright_cyan]📞 TARGETS ({len(nums)}): {', '.join('+' + n for n in nums)}[/dim bright_cyan]")
            sline()
            return nums
        console.print("[bold red]❌ INVALID. ENTER AT LEAST ONE VALID NUMBER (10+ DIGITS).[/bold red]")

def ask_mention_target():
    console.print("[bold bright_yellow]👤 MENTION TARGET (OPTIONAL)[/bold bright_yellow]")
    console.print("[dim bright_cyan]USE _ / - , OR SPACE | 'ALL' FOR @ALL | BLANK = NONE[/dim bright_cyan]")
    sline()
    raw = stylish_input("MENTION (BLANK=NO MENTION)", color="bright_cyan")
    if not raw:
        sline()
        return ("none", None)

    raw_lower = raw.strip().lower()
    if raw_lower == "all":
        sline()
        return ("all", None)

    nums = parse_multiple_numbers(raw)
    if nums:
        console.print(f"[dim bright_cyan]📞 MENTIONS ({len(nums)}): {' '.join('@' + n for n in nums)}[/dim bright_cyan]")
        sline()
        return ("multi", nums)

    console.print("[bold bright_red]❌ INVALID MENTION. USING NO MENTION.[/bold bright_red]")
    sline()
    return ("none", None)

# ============================================================
# 8. FILE PICKER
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

        if ext in [".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"]:
            return "image", ext
        if ext in [".mp4", ".mkv", ".mov", ".avi", ".3gp", ".webm"]:
            return "video", ext
        if ext in [".mp3", ".ogg", ".opus", ".wav", ".m4a", ".aac", ".flac"]:
            return "audio", ext
        if ext in [".txt", ".text", ".csv", ".log"]:
            return "text", ext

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
        try:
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
                nxt = normalize_android_path(stylish_input("PATH (OR 'Q')", color="bright_yellow"))
                clear_last_lines(lines_printed + 1)
                if nxt.lower() == "q":
                    return None
                if os.path.isdir(nxt):
                    cur = nxt
                continue

            lines_printed += capture_and_print(make_table("📁 CHOOSE FILE",
                                     [("#", "dim"), ("NAME", "bright_cyan"), ("TYPE/SIZE", "bright_green")], rows))
            lines_printed += capture_and_print(f"[dim bright_cyan]{LINE}[/dim bright_cyan]")
            sel = stylish_input("SELECT # (OR 'Q')", color="bright_green")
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
        except Exception:
            return None

def _android_picker():
    try:
        if not (os.path.exists("/data/data/com.termux") and shutil.which("termux-storage-get")):
            console.print("[bold yellow]⚠ ANDROID PICKER NOT AVAILABLE.[/bold yellow]")
            return None
        temp_path = os.path.join(os.getcwd(), f"picked_{int(time.time())}.bin")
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
    except Exception as e:
        console.print(f"[bold yellow]⚠ PICKER ERROR: {e}[/bold yellow]")
    return None

def pick_file_termux(desc="ENTER MESSAGE FILE"):
    while True:
        try:
            console.print(f"[bold bright_yellow]📂 {str(desc).upper()}[/bold bright_yellow]")
            console.print(f"[dim bright_cyan]DEFAULT: {DEFAULT_EMOJI_FILE}[/dim bright_cyan]")
            raw = stylish_input("FILE (ENTER=DEFAULT, P=PICKER, B=BROWSER)", color="bright_green")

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
                type_labels = {"text": "TXT.", "image": "IMAGE", "video": "VIDEO",
                               "audio": "AUDIO", "document": "DOC"}
                label = type_labels.get(ftype, ftype.upper())
                console.print(f"[bold bright_green]✅ {label} FILE LOADED[/bold bright_green]")
                sline()
                return path

            if mode == "direct":
                clear_last_lines(3)
            console.print("[bold bright_red]❌ FILE NOT FOUND. TRY AGAIN.[/bold bright_red]")
        except Exception:
            continue

def load_message_payload():
    try:
        path = pick_file_termux("ENTER MESSAGE FILE — SPORTS MODE")
        if not path:
            return {'lines': [], 'body': '', 'path': None, 'type': None, 'mime': None, 'filename': None}
        ftype, _ = detect_file_type(path)

        if ftype == "text":
            try:
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
                raw_lines = content.splitlines()
                lines = [l.strip() for l in raw_lines if l.strip()]
                if not lines:
                    lines = ["(EMPTY FILE)"]
                console.print(f"[dim bright_cyan]📄 {len(lines)} VALID LINES LOADED[/dim bright_cyan]")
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
    except Exception:
        return {'lines': [], 'body': '', 'path': None, 'type': None, 'mime': None, 'filename': None}

# ============================================================
# 9. GROUP EXTRACTION + PARTICIPANTS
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

def extract_participants_from_group_obj(g):
    participants = []
    try:
        p_list = None
        if isinstance(g, dict):
            p_list = g.get("participants") or g.get("members")
        else:
            p_list = getattr(g, "participants", None) or getattr(g, "members", None)
        if p_list:
            for p in p_list:
                if isinstance(p, dict):
                    jid = p.get("id") or p.get("jid") or p.get("user")
                else:
                    jid = getattr(p, "id", None) or getattr(p, "jid", None) or getattr(p, "user", None)
                if jid and "@" in str(jid):
                    participants.append(str(jid))
    except Exception:
        pass
    return participants

def extract_groups_from_client(client):
    groups = {}
    try:
        def add_raw(obj, fallback_id=None):
            if obj is None:
                return
            if isinstance(obj, dict):
                if any(k in obj for k in ("id", "jid", "subject", "name")):
                    gid, gname = parse_group_obj(obj, fallback_id)
                    if gid:
                        groups[gid] = {"id": gid, "name": gname, "participants": extract_participants_from_group_obj(obj)}
                else:
                    for k, v in obj.items():
                        gid, gname = parse_group_obj(v, fallback_id=k)
                        if gid:
                            groups[gid] = {"id": gid, "name": gname, "participants": extract_participants_from_group_obj(v)}
            elif isinstance(obj, (list, tuple, set)):
                for item in obj:
                    add_raw(item)
            else:
                gid, gname = parse_group_obj(obj, fallback_id=fallback_id)
                if gid:
                    groups[gid] = {"id": gid, "name": gname, "participants": extract_participants_from_group_obj(obj)}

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
    except Exception:
        pass
    return list(groups.values())

async def fetch_group_participants(client, group_jid):
    for method_name in (
        "group_metadata", "fetch_group_metadata", "get_group_metadata",
        "group_metadata_raw", "get_group_info", "fetch_group_info",
        "group_fetch_metadata"
    ):
        fn = getattr(client, method_name, None)
        if callable(fn):
            try:
                res = fn(group_jid)
                if asyncio.iscoroutine(res):
                    res = await asyncio.wait_for(res, timeout=10)
                parts = extract_participants_from_group_obj(res)
                if parts:
                    return parts
            except Exception:
                pass

    for g in extract_groups_from_client(client):
        if g.get("id") == group_jid and g.get("participants"):
            return g["participants"]

    try:
        groups_obj = getattr(client, "groups", None)
        if isinstance(groups_obj, dict) and group_jid in groups_obj:
            return extract_participants_from_group_obj(groups_obj[group_jid])
    except Exception:
        pass

    return []

# ============================================================
# 10. USER NAME EXTRACTOR
# ============================================================
def get_self_jid(client):
    try:
        me = None
        creds = getattr(client, "creds", None) or getattr(client, "auth_state", None)
        if creds:
            me = getattr(creds, "me", None) or (creds.get("me") if isinstance(creds, dict) else None)
        if me:
            if isinstance(me, dict):
                return str(me.get("id", "")).split(":")[0]
            return str(getattr(me, "id", "")).split(":")[0]
    except Exception:
        pass
    return ""

def extract_user_name(client, auth_dir=USER_AUTH_DIR):
    candidates = []
    try:
        creds_path = os.path.join(auth_dir, "creds.json")
        if os.path.isfile(creds_path):
            with open(creds_path, "r", encoding="utf-8", errors="ignore") as f:
                data = json.load(f)
            me = data.get("me") or {}
            if isinstance(me, dict):
                for k in ("name", "notify", "verifiedName", "verified_name", "pushName", "id"):
                    v = me.get(k)
                    if v:
                        candidates.append(str(v))
    except Exception:
        pass

    try:
        for attr in ["user", "creds", "auth_state", "authState", "state", "store", "me"]:
            try:
                obj = getattr(client, attr, None)
                if not obj:
                    continue
                if isinstance(obj, dict):
                    for k in ("name", "notify", "verifiedName", "verified_name", "pushName", "id"):
                        if obj.get(k):
                            candidates.append(str(obj.get(k)))
                    me = obj.get("me")
                    if isinstance(me, dict):
                        for k in ("name", "notify", "verifiedName", "verified_name", "pushName", "id"):
                            if me.get(k):
                                candidates.append(str(me.get(k)))
                else:
                    for k in ("name", "notify", "verifiedName", "verified_name", "pushName", "id"):
                        v = getattr(obj, k, None)
                        if v:
                            candidates.append(str(v))
                    me = getattr(obj, "me", None)
                    if me:
                        for k in ("name", "notify", "verifiedName", "verified_name", "pushName", "id"):
                            v = getattr(me, k, None)
                            if v:
                                candidates.append(str(v))
            except Exception:
                pass
    except Exception:
        pass

    for c in candidates:
        c = c.strip()
        if not c or c.lower() in ("none", "null"):
            continue
        if "@s.whatsapp.net" in c or "@c.us" in c:
            num = c.split("@")[0].split(":")[0]
            if num.isdigit():
                return num
        if not c.isdigit() and len(c) > 1:
            return c.upper()
    for c in candidates:
        c = c.strip()
        if c.isdigit() and len(c) >= 10:
            return c
    return "WHATSAPP USER"

# ============================================================
# 11. PAIRING & AUTO-CONNECT
# ============================================================
class AppState:
    def __init__(self):
        self.client = None
        self.live_groups = {}
        self.phone = None
        self.user_name = "NOT CONNECTED"
        self.connected = False
        self.already_paired = False

async def connect_whatsapp(phone_number=None, mode="pair", state=None, auth_dir=USER_AUTH_DIR):
    from pyleys import Devices, SocketConfig, make_wa_client

    os.makedirs(auth_dir, exist_ok=True)

    console.print("[bold bright_cyan]🔗 CONNECTING TO WHATSAPP...[/bold bright_cyan]")
    sline()

    try:
        client = await make_wa_client(
            auth_folder=auth_dir,
            config=SocketConfig(browser=Devices.mac_os.chrome(), country_code="IN"),
        )
    except Exception as e:
        console.print(f"[bold red]❌ CLIENT INIT FAILED: {e}[/bold red]")
        return None, {}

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
                    live_groups[gid] = {
                        "id": gid,
                        "name": gname,
                        "participants": extract_participants_from_group_obj(g)
                    }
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
        async with code_lock:
            if code_sent or not phone_number:
                return
            code_sent = True
            try:
                console.print("[bold bright_yellow]⏳ REQUESTING PAIRING CODE...[/bold bright_yellow]")
                code = await client.request_pairing_code(phone_number)
                if code and str(code).lower() != "none":
                    console.print(f"[bold bright_green]✅ PAIRING CODE:[/bold bright_green] [bold white on blue]  {str(code).upper()}  [/bold white on blue]")
                    sline()
                else:
                    console.print("[bold red]❌ CODE WAS NONE. RETRYING...[/bold red]")
                    sline()
                    code_sent = False
            except Exception as e:
                console.print(f"[bold red]❌ PAIRING FAILED: {e}[/bold red]")
                sline()
                code_sent = False

    async def on_update(update):
        try:
            conn = None
            qr = None
            if isinstance(update, dict):
                conn = update.get("connection")
                qr = update.get("qr")
            else:
                conn = getattr(update, "connection", None)
                qr = getattr(update, "qr", None)

            if conn:
                conn_str = str(conn).lower()
                if conn_str == "open":
                    paired.set()
            if qr and mode == "pair" and phone_number and not code_sent:
                await request_code_once()
        except Exception:
            pass

    try:
        client.on("connection.update", on_update)
    except Exception:
        pass

    try:
        asyncio.create_task(client.connect())
    except Exception as e:
        console.print(f"[bold red]❌ CONNECT FAILED: {e}[/bold red]")
        return None, {}

    if mode == "pair" and phone_number:
        await asyncio.sleep(3)
        if not code_sent:
            await request_code_once()

    try:
        await asyncio.wait_for(paired.wait(), timeout=180)
    except asyncio.TimeoutError:
        console.print("[bold red]❌ CONNECTION TIMED OUT.[/bold red]")
        return None, {}

    await asyncio.sleep(6)
    user_name = extract_user_name(client, auth_dir)
    if state:
        state.user_name = user_name
        state.connected = True
        state.client = client
        state.live_groups.update(live_groups)
    return client, live_groups

async def auto_ensure_connected(state):
    if state.client and state.connected:
        return True
    creds_path = os.path.join(USER_AUTH_DIR, "creds.json")
    if not os.path.isfile(creds_path):
        console.print("[bold bright_red]❌ NO SAVED PAIRING! FIRST USE OPTION 1 (PAIR WHATSAPP & LOGIN).[/bold bright_red]")
        sline()
        return False

    console.print("[bold bright_yellow]🔄 AUTO-CONNECTING SAVED SESSION...[/bold bright_yellow]")
    sline()
    client, groups = await connect_whatsapp(phone_number=None, mode="reconnect", state=state)
    if client:
        clear_screen()
        show_logo(fast=True)
        console.print(f"[bold bright_green]✅ SAVED SESSION CONNECTED[/bold bright_green]")
        console.print(f"[bold bright_yellow]👤 NAME:[/bold bright_yellow] [bold bright_cyan]{state.user_name}[/bold bright_cyan]")
        dline()
        return True
    console.print("[bold bright_red]❌ AUTO-CONNECT FAILED.[/bold bright_red]")
    sline()
    return False

# ============================================================
# 🔐 12. APPROVAL SYSTEM — WHATSAPP FUNCTIONS
# ============================================================
async def send_approval_request_to_admin(client, key, name):
    """Send approval request via WhatsApp to admin"""
    try:
        jid = get_admin_jid()
        text = (
            f"🔐 *APPROVAL REQUEST*\n"
            f"━━━━━━━━━━━━━━━━\n"
            f"🔑 KEY: `{key}`\n"
            f"👤 NAME: {name}\n"
            f"━━━━━━━━━━━━━━━━\n"
            f"REPLY WITH:\n"
            f"✅ `APPROVE {key}`\n"
            f"❌ `REJECT {key}`"
        )
        success = await send_message_raw(client, jid, text, None, None, None)
        return success
    except Exception as e:
        console.print(f"[dim red]⚠ SEND REQUEST ERROR: {e}[/dim red]")
        return False

async def wait_for_admin_approval(client, key, timeout=600):
    """Wait for admin's reply containing APPROVE or REJECT + key"""
    result = {"approved": False, "status": "pending"}
    event = asyncio.Event()

    def on_message(msg):
        try:
            text = ""
            from_jid = ""
            if isinstance(msg, dict):
                m = msg.get("message", {})
                if isinstance(m, dict):
                    text = str(m.get("conversation", "")) or str(
                        m.get("extendedTextMessage", {}).get("text", "")
                    )
                k = msg.get("key", {})
                if isinstance(k, dict):
                    from_jid = str(k.get("remoteJid", ""))
            else:
                text = str(getattr(msg, "text", "") or "")
                k = getattr(msg, "key", None)
                if k:
                    from_jid = str(getattr(k, "remoteJid", "") or "")

            if ADMIN_SHORT not in from_jid and ADMIN_PHONE not in from_jid:
                return

            text_u = text.upper().strip()
            key_in_msg = key in text_u

            if key_in_msg:
                if "APPROVE" in text_u and "REJECT" not in text_u:
                    result["approved"] = True
                    result["status"] = "approved"
                    event.set()
                elif "REJECT" in text_u:
                    result["approved"] = False
                    result["status"] = "rejected"
                    event.set()
        except Exception:
            pass

    # Register listener on multiple event names (pyleys compatibility)
    for ev in ["messages.upsert", "message.new", "message", "messages"]:
        try:
            client.on(ev, on_message)
        except Exception:
            pass

    try:
        await asyncio.wait_for(event.wait(), timeout=timeout)
    except asyncio.TimeoutError:
        result["status"] = "timeout"

    return result

# ============================================================
# 🔐 13. USER APPROVAL FLOW
# ============================================================
async def user_approval_flow(state):
    """Complete approval flow for user"""
    data = load_approval()

    # Already approved
    if data.get("approved"):
        console.print(f"[bold bright_green]✅ APPROVED: {data.get('my_name', 'USER')}[/bold bright_green]")
        sline()
        return True

    # Pending — resume
    if data.get("status") == "pending":
        requested_at = data.get("requested_at", 0)
        elapsed = time.time() - requested_at
        if elapsed < 3600:
            console.print(f"[bold bright_yellow]⏳ APPROVAL PENDING ({int(elapsed)}s ago)[/bold bright_yellow]")
            console.print(f"[dim bright_cyan]KEY: {data.get('my_key')}[/dim bright_cyan]")
            console.print(f"[dim bright_cyan]NAME: {data.get('my_name')}[/dim bright_cyan]")
            sline()

            if not state.client:
                creds_path = os.path.join(USER_AUTH_DIR, "creds.json")
                if os.path.isfile(creds_path):
                    console.print("[bold bright_yellow]🔄 RECONNECTING SAVED SESSION...[/bold bright_yellow]")
                    client, _ = await connect_whatsapp(phone_number=None, mode="reconnect", state=state)
                    if client:
                        state.client = client

            if state.client:
                console.print("[bold bright_yellow]⏳ RESUMING WAIT FOR ADMIN...[/bold bright_yellow]")
                res = await wait_for_admin_approval(state.client, data.get("my_key"))
                if res["approved"]:
                    data["approved"] = True
                    data["status"] = "approved"
                    save_approval(data)
                    console.print("[bold bright_green]✅ APPROVED![/bold bright_green]")
                    return True
                else:
                    console.print("[bold bright_red]❌ APPROVAL DENIED OR TIMEOUT.[/bold bright_red]")
                    data["status"] = "none"
                    save_approval(data)
                    return False
            else:
                console.print("[bold red]❌ NO SAVED SESSION. RESTARTING APPROVAL.[/bold red]")
                data["status"] = "none"
                save_approval(data)

    # Fresh approval needed
    console.print("[bold bright_yellow]🔐 APPROVAL REQUIRED[/bold bright_yellow]")
    console.print("[dim bright_cyan]ENTER YOUR 15-DIGIT UNIQUE KEY FROM ADMIN[/dim bright_cyan]")
    console.print(f"[dim bright_cyan]ADMIN: +{ADMIN_PHONE} ({ADMIN_NAME})[/dim bright_cyan]")
    sline()

    while True:
        key = stylish_input("15-DIGIT KEY", color="bright_green")
        if validate_key_format(key):
            break
        console.print("[bold red]❌ INVALID. MUST BE EXACTLY 15 DIGITS.[/bold red]")

    name = stylish_input("YOUR NAME", color="bright_yellow")
    if not name:
        name = "USER"
    sline()

    # Save pending
    data["my_key"] = key
    data["my_name"] = name
    data["status"] = "pending"
    data["requested_at"] = time.time()
    save_approval(data)

    # Ensure WhatsApp connection
    if not state.client:
        creds_path = os.path.join(USER_AUTH_DIR, "creds.json")
        if os.path.isfile(creds_path):
            console.print("[bold bright_yellow]🔄 CONNECTING SAVED SESSION...[/bold bright_yellow]")
            client, _ = await connect_whatsapp(phone_number=None, mode="reconnect", state=state)
            if client:
                state.client = client

    if not state.client:
        console.print("[bold bright_yellow]📱 PAIRING WHATSAPP FOR APPROVAL...[/bold bright_yellow]")
        console.print("[dim bright_cyan]YOU NEED WHATSAPP PAIRED TO SEND APPROVAL REQUEST[/dim bright_cyan]")
        sline()
        phone = get_phone()
        state.phone = phone
        try:
            if os.path.isdir(USER_AUTH_DIR):
                shutil.rmtree(USER_AUTH_DIR, ignore_errors=True)
            os.makedirs(USER_AUTH_DIR, exist_ok=True)
        except Exception:
            pass
        client, _ = await connect_whatsapp(phone_number=phone, mode="pair", state=state, auth_dir=USER_AUTH_DIR)
        if not client:
            console.print("[bold bright_red]❌ PAIRING FAILED.[/bold bright_red]")
            return False
        state.client = client

    # Send request
    console.print("[bold bright_yellow]📤 SENDING APPROVAL REQUEST TO ADMIN...[/bold bright_yellow]")
    sent = await send_approval_request_to_admin(state.client, key, name)
    if not sent:
        console.print("[bold bright_red]❌ FAILED TO SEND REQUEST.[/bold bright_red]")
        return False

    console.print("[bold bright_green]✅ REQUEST SENT TO ADMIN[/bold bright_green]")
    console.print(f"[dim bright_cyan]ADMIN: +{ADMIN_PHONE}[/dim bright_cyan]")
    console.print(f"[dim bright_cyan]YOUR KEY: {key}[/dim bright_cyan]")
    console.print(f"[dim bright_cyan]YOUR NAME: {name}[/dim bright_cyan]")
    console.print("[bold bright_yellow]⏳ WAITING FOR ADMIN APPROVAL...[/bold bright_yellow]")
    console.print("[dim bright_cyan]ADMIN WILL REPLY WITH 'APPROVE {key}' OR 'REJECT {key}'[/dim bright_cyan]")
    sline()

    # Wait for response
    res = await wait_for_admin_approval(state.client, key)

    if res["approved"]:
        data["approved"] = True
        data["status"] = "approved"
        save_approval(data)
        console.print("[bold bright_green]✅ APPROVAL GRANTED![/bold bright_green]")
        dline()
        return True
    else:
        data["status"] = "none" if res["status"] == "rejected" else "pending"
        save_approval(data)
        console.print(f"[bold bright_red]❌ APPROVAL {res['status'].upper()}[/bold bright_red]")
        return False

# ============================================================
# 🔐 14. ADMIN PANEL
# ============================================================
async def admin_panel(state):
    """Admin panel — runs as 7209101285"""
    clear_screen()
    print()
    console.print(Align.center(Text("🔐 ADMIN APPROVAL PANEL 🔐", style="bold bright_magenta")))
    console.print(Align.center(Text(f"ADMIN: +{ADMIN_PHONE} ({ADMIN_NAME})", style="bold bright_cyan")))
    dline()
    print()

    # Connect admin WhatsApp
    creds_path = os.path.join(ADMIN_AUTH_DIR, "creds.json")
    if os.path.isfile(creds_path):
        try:
            with open(creds_path) as f:
                creds = json.load(f)
            me_id = str(creds.get("me", {}).get("id", "")).split(":")[0]
            if ADMIN_SHORT in me_id or ADMIN_PHONE in me_id:
                console.print("[bold bright_green]✅ ADMIN SESSION FOUND. RECONNECTING...[/bold bright_green]")
                client, _ = await connect_whatsapp(phone_number=None, mode="reconnect", state=state, auth_dir=ADMIN_AUTH_DIR)
                if client:
                    state.client = client
        except Exception:
            pass

    if not state.client:
        console.print("[bold bright_yellow]📱 CONNECTING ADMIN WHATSAPP...[/bold bright_yellow]")
        console.print(f"[dim bright_cyan]ADMIN: +{ADMIN_PHONE}[/dim bright_cyan]")
        sline()
        try:
            if os.path.isdir(ADMIN_AUTH_DIR):
                shutil.rmtree(ADMIN_AUTH_DIR, ignore_errors=True)
            os.makedirs(ADMIN_AUTH_DIR, exist_ok=True)
        except Exception:
            pass
        client, _ = await connect_whatsapp(phone_number=ADMIN_PHONE, mode="pair", state=state, auth_dir=ADMIN_AUTH_DIR)
        if not client:
            console.print("[bold bright_red]❌ ADMIN CONNECTION FAILED.[/bold bright_red]")
            return
        state.client = client

    console.print("[bold bright_green]✅ ADMIN WHATSAPP CONNECTED[/bold bright_green]")
    sline()

    # Set up listener for incoming requests
    def on_msg(msg):
        try:
            text = ""
            from_jid = ""
            if isinstance(msg, dict):
                m = msg.get("message", {})
                if isinstance(m, dict):
                    text = str(m.get("conversation", "")) or str(
                        m.get("extendedTextMessage", {}).get("text", "")
                    )
                k = msg.get("key", {})
                if isinstance(k, dict):
                    from_jid = str(k.get("remoteJid", ""))
            else:
                text = str(getattr(msg, "text", "") or "")
                k = getattr(msg, "key", None)
                if k:
                    from_jid = str(getattr(k, "remoteJid", "") or "")

            if "APPROVAL REQUEST" in text.upper() or "KEY:" in text.upper():
                key_match = re.search(r"KEY[:\s]+`?(\d{15})`?", text.upper())
                name_match = re.search(r"NAME[:\s]+([^\n\r]+)", text.upper())
                if key_match:
                    key = key_match.group(1)
                    name = name_match.group(1).strip() if name_match else "USER"
                    ad = load_admin()
                    ad["pending"][key] = {
                        "name": name,
                        "from": from_jid,
                        "time": time.time()
                    }
                    save_admin(ad)
                    console.print(f"\n[bold bright_green]📥 NEW REQUEST: {key} ({name})[/bold bright_green]")
                    console.print("[dim bright_cyan]GO TO MENU OPTION 4 TO VIEW PENDING[/dim bright_cyan]")
        except Exception:
            pass

    for ev in ["messages.upsert", "message.new", "message", "messages"]:
        try:
            state.client.on(ev, on_msg)
        except Exception:
            pass

    # Admin menu loop
    while True:
        try:
            dline()
            admin_data = load_admin()
            tbl = Table(box=box.SQUARE, show_header=False, border_style="bright_magenta", expand=True, padding=(0, 1))
            tbl.add_column(justify="center", ratio=1)
            tbl.add_column(justify="center", ratio=1)
            tbl.add_column(justify="center", ratio=1)

            tbl.add_row(
                "[bold bright_green]1.[/bold bright_green] [bright_white]➕ ADD APPROVAL[/bright_white]\n[dim]ADD KEY + NAME[/dim]",
                "[bold bright_green]2.[/bold bright_green] [bright_white]➖ REMOVE APPROVAL[/bright_white]\n[dim]REMOVE KEY[/dim]",
                "[bold bright_green]3.[/bold bright_green] [bright_white]📋 CHECK ALL[/bright_white]\n[dim]VIEW KEYS[/dim]"
            )
            tbl.add_row(
                "[bold bright_green]4.[/bold bright_green] [bright_white]⏳ VIEW PENDING[/bright_white]\n[dim]REQUESTS[/dim]",
                "[bold bright_green]5.[/bold bright_green] [bright_white]✅ APPROVE PENDING[/bright_white]\n[dim]SEND APPROVE[/dim]",
                "[bold bright_green]6.[/bold bright_green] [bright_white]❌ REJECT PENDING[/bright_white]\n[dim]SEND REJECT[/dim]"
            )
            tbl.add_row(
                "[bold bright_green]7.[/bold bright_green] [bright_white]📊 STATS[/bright_white]\n[dim]VIEW COUNTS[/dim]",
                "[bold bright_green]8.[/bold bright_green] [bright_white]🚪 EXIT ADMIN[/bright_white]\n[dim]BACK TO EXIT[/dim]",
                ""
            )

            panel = Panel(
                Group(
                    Align.center(Text("🔐 ADMIN PANEL 🔐", style="bold bright_magenta")),
                    Text(""),
                    tbl,
                    Text(""),
                    Text.from_markup(f"[bright_cyan]KEYS:[/bright_cyan] [bold bright_green]{len(admin_data['keys'])}[/bold bright_green]  |  [bright_cyan]PENDING:[/bright_cyan] [bold bright_yellow]{len(admin_data['pending'])}[/bold bright_yellow]")
                ),
                title="[bold bright_yellow]⚡ ADMIN MENU ⚡[/bold bright_yellow]",
                border_style="bright_magenta",
                width=BOX_WIDTH,
                expand=False
            )
            menu_lines = capture_and_print(panel)
            sline()
            choice = stylish_input("SELECT (1-8)", color="bright_yellow")
            clear_last_lines(menu_lines + 2)
        except (KeyboardInterrupt, EOFError):
            break

        if choice == "1":
            # ADD APPROVAL
            while True:
                key = stylish_input("15-DIGIT KEY", color="bright_green")
                if validate_key_format(key):
                    break
                console.print("[bold red]❌ INVALID. 15 DIGITS.[/bold red]")
            name = stylish_input("USER NAME", color="bright_yellow") or "USER"
            sline()
            ad = load_admin()
            ad["keys"][key] = {"name": name, "added": time.time()}
            save_admin(ad)
            console.print(f"[bold bright_green]✅ ADDED: {key} ({name})[/bold bright_green]")
            sline()

        elif choice == "2":
            # REMOVE APPROVAL
            key = stylish_input("KEY TO REMOVE", color="bright_red")
            ad = load_admin()
            if key in ad["keys"]:
                name = ad["keys"][key].get("name", "")
                del ad["keys"][key]
                save_admin(ad)
                console.print(f"[bold bright_green]✅ REMOVED: {key} ({name})[/bold bright_green]")
            else:
                console.print("[bold red]❌ NOT FOUND.[/bold red]")
            sline()

        elif choice == "3":
            # CHECK ALL
            ad = load_admin()
            if not ad["keys"]:
                console.print("[bold yellow]⚠ NO APPROVALS YET.[/bold yellow]")
            else:
                rows = []
                for i, (k, v) in enumerate(ad["keys"].items(), 1):
                    ago = int(time.time() - v.get("added", 0))
                    rows.append((str(i), k, v.get("name", ""), f"{ago}s ago"))
                console.print(make_table("ALL APPROVALS",
                    [("#", "dim"), ("KEY", "bright_green"), ("NAME", "bright_cyan"), ("ADDED", "dim")], rows))
            sline()

        elif choice == "4":
            # VIEW PENDING
            ad = load_admin()
            if not ad["pending"]:
                console.print("[bold yellow]⚠ NO PENDING REQUESTS.[/bold yellow]")
            else:
                rows = []
                for i, (k, v) in enumerate(ad["pending"].items(), 1):
                    ago = int(time.time() - v.get("time", 0))
                    rows.append((str(i), k, v.get("name", ""), f"{ago}s ago"))
                console.print(make_table("PENDING REQUESTS",
                    [("#", "dim"), ("KEY", "bright_yellow"), ("NAME", "bright_cyan"), ("TIME", "dim")], rows))
            sline()

        elif choice == "5":
            # APPROVE PENDING
            ad = load_admin()
            if not ad["pending"]:
                console.print("[bold yellow]⚠ NO PENDING.[/bold yellow]")
                sline()
                continue
            key = stylish_input("KEY TO APPROVE", color="bright_green")
            if key in ad["pending"]:
                name = ad["pending"][key].get("name", "USER")
                from_jid = ad["pending"][key].get("from", "")
                ad["keys"][key] = {"name": name, "added": time.time()}
                del ad["pending"][key]
                save_admin(ad)
                console.print(f"[bold bright_green]✅ APPROVED: {key} ({name})[/bold bright_green]")
                if state.client and from_jid:
                    try:
                        await send_message_raw(
                            state.client, from_jid,
                            f"✅ *APPROVED*\n"
                            f"━━━━━━━━━━━━━━━━\n"
                            f"🔑 KEY: {key}\n"
                            f"👤 NAME: {name}\n"
                            f"━━━━━━━━━━━━━━━━\n"
                            f"🚀 YOU CAN NOW USE NADEEM TOOL v9.8!",
                            None, None, None
                        )
                        console.print("[bold bright_green]📤 APPROVAL SENT TO USER[/bold bright_green]")
                    except Exception as e:
                        console.print(f"[dim red]⚠ SEND ERROR: {e}[/dim red]")
                else:
                    console.print("[dim bright_cyan]REPLY ON WHATSAPP: APPROVE " + key + "[/dim bright_cyan]")
            else:
                console.print("[bold red]❌ KEY NOT IN PENDING.[/bold red]")
            sline()

        elif choice == "6":
            # REJECT PENDING
            ad = load_admin()
            if not ad["pending"]:
                console.print("[bold yellow]⚠ NO PENDING.[/bold yellow]")
                sline()
                continue
            key = stylish_input("KEY TO REJECT", color="bright_red")
            if key in ad["pending"]:
                from_jid = ad["pending"][key].get("from", "")
                del ad["pending"][key]
                save_admin(ad)
                console.print(f"[bold bright_green]✅ REJECTED: {key}[/bold bright_green]")
                if state.client and from_jid:
                    try:
                        await send_message_raw(
                            state.client, from_jid,
                            f"❌ *REJECTED*\n"
                            f"━━━━━━━━━━━━━━━━\n"
                            f"🔑 KEY: {key}\n"
                            f"━━━━━━━━━━━━━━━━\n"
                            f"PLEASE CONTACT ADMIN: +{ADMIN_PHONE}",
                            None, None, None
                        )
                        console.print("[bold bright_green]📤 REJECTION SENT[/bold bright_green]")
                    except Exception as e:
                        console.print(f"[dim red]⚠ SEND ERROR: {e}[/dim red]")
                else:
                    console.print("[dim bright_cyan]REPLY ON WHATSAPP: REJECT " + key + "[/dim bright_cyan]")
            else:
                console.print("[bold red]❌ KEY NOT IN PENDING.[/bold red]")
            sline()

        elif choice == "7":
            # STATS
            ad = load_admin()
            console.print(make_panel(
                f"[bold bright_green]TOTAL APPROVED: {len(ad['keys'])}[/bold bright_green]\n"
                f"[bold bright_yellow]TOTAL PENDING: {len(ad['pending'])}[/bold bright_yellow]",
                title="APPROVAL STATS"))
            sline()

        elif choice == "8":
            console.print("[bold bright_yellow]👋 EXITING ADMIN PANEL...[/bold bright_yellow]")
            break
        else:
            console.print("[bold red]❌ INVALID. CHOOSE 1-8.[/bold red]")
            sline()

# ============================================================
# 15. GROUP FETCH
# ============================================================
async def fetch_groups_smart(client, live_groups):
    groups = dict(live_groups)
    try:
        for attr in dir(client):
            low = attr.lower()
            if "group" in low and any(k in low for k in ("fetch", "get", "all", "participating", "list")):
                fn = getattr(client, attr, None)
                if callable(fn):
                    try:
                        res = fn()
                        if asyncio.iscoroutine(res):
                            res = await asyncio.wait_for(res, timeout=15)
                        if res:
                            if isinstance(res, dict):
                                for k, v in res.items():
                                    gid, gname = parse_group_obj(v, fallback_id=k)
                                    if gid:
                                        groups[gid] = {"id": gid, "name": gname, "participants": extract_participants_from_group_obj(v)}
                            elif isinstance(res, list):
                                for v in res:
                                    gid, gname = parse_group_obj(v)
                                    if gid:
                                        groups[gid] = {"id": gid, "name": gname, "participants": extract_participants_from_group_obj(v)}
                            if groups:
                                return list(groups.values())
                    except Exception:
                        continue
        for g in extract_groups_from_client(client):
            groups[g["id"]] = g
        if groups:
            return list(groups.values())
        await asyncio.sleep(5)
        for g in extract_groups_from_client(client):
            groups[g["id"]] = g
    except Exception:
        pass
    return list(groups.values())

# ============================================================
# 16. CORE SEND
# ============================================================
def build_caption(header, body, last):
    parts = [p for p in (header, body, last) if p and str(p).strip()]
    return " ".join(parts)

def generate_valid_nonce():
    return uuid.uuid4().hex[:16].upper()

async def reset_signal_session(client, jid):
    try:
        auth = getattr(client, "auth_state", None) or getattr(client, "authState", None)
        if auth and hasattr(auth, "keys") and auth.keys:
            keys = auth.keys
            if hasattr(keys, "set"):
                try:
                    await keys.set({
                        "session": {jid: None},
                        "sender-key": {jid: None},
                        "sender-key-memory": {jid: None},
                        "device-list": {jid: None},
                    })
                except Exception:
                    pass
        store = getattr(client, "store", None)
        if store and hasattr(store, "contacts") and isinstance(store.contacts, dict):
            store.contacts.pop(jid, None)
    except Exception:
        pass

async def force_assert_sessions(client, jid):
    try:
        for name in ("assert_sessions", "assertSessions"):
            fn = getattr(client, name, None)
            if callable(fn):
                try:
                    res = fn([jid], True)
                    if asyncio.iscoroutine(res):
                        await asyncio.wait_for(res, timeout=8)
                except Exception:
                    try:
                        res = fn([jid])
                        if asyncio.iscoroutine(res):
                            await asyncio.wait_for(res, timeout=8)
                    except Exception:
                        pass
    except Exception:
        pass

async def invoke_send_any(client, jid, payload, nonce=None):
    send_fns = []
    for name in ("send_message", "sendMessage"):
        fn = getattr(client, name, None)
        if callable(fn):
            send_fns.append(fn)

    if not send_fns:
        return False

    for fn in send_fns:
        attempts = []
        attempts.append(lambda f=fn: f(jid, payload))
        if nonce:
            attempts.append(lambda f=fn: f(jid, payload, {"nonce": nonce}))
        attempts.append(lambda f=fn: f(jid=jid, message=payload))
        attempts.append(lambda f=fn: f(jid=jid, content=payload))

        for call in attempts:
            try:
                res = call()
                if asyncio.iscoroutine(res):
                    await asyncio.wait_for(res, timeout=15)
                return True
            except TypeError:
                continue
            except Exception:
                continue

    return False

async def send_message_raw(client, jid, full_text, media_path, media_type, mime,
                           mentions=None, mention_all=False, group_participants=None):
    if not client:
        return False

    await reset_signal_session(client, jid)
    await force_assert_sessions(client, jid)
    await asyncio.sleep(0.25)

    self_jid = get_self_jid(client)
    participant_jids = group_participants or []
    if mention_all and not participant_jids:
        participant_jids = await fetch_group_participants(client, jid)

    if media_path and media_type and os.path.isfile(media_path):
        try:
            with open(media_path, "rb") as f:
                data = f.read()
        except Exception:
            return False

        payload = {media_type: data}
        if media_type != "audio" and full_text:
            payload["caption"] = full_text
        if media_type == "document":
            payload["fileName"] = os.path.basename(media_path)
            payload["mimetype"] = mime or "application/octet-stream"
        elif mime:
            payload["mimetype"] = mime

        if mention_all:
            payload["mention_all"] = True
        if mentions:
            payload["mentions"] = mentions

        if await invoke_send_any(client, jid, payload):
            return True
        return False

    payload = {"text": full_text}
    if mention_all:
        payload["mention_all"] = True
    if mentions:
        payload["mentions"] = mentions

    if await invoke_send_any(client, jid, payload):
        return True
    return False

# ============================================================
# 17. SEND LOOP
# ============================================================
async def send_payload_once(client, jid, target_name, header, payload, last, speed,
                            mention_target=None, mention_type="none", group_participants=None):
    target_u = str(target_name).upper()
    lines = payload.get('lines', [])

    mentions = None
    mention_all = False
    mention_prefix = ""
    participant_jids = group_participants or []

    if mention_type in ("phone", "multi") and mention_target:
        nums = mention_target if isinstance(mention_target, list) else [mention_target]
        mentions = []
        prefixes = []
        for n in nums:
            n_str = str(n).strip()
            if "@" in n_str:
                mentions.append(n_str)
                prefixes.append("@" + n_str.split("@")[0] + " ")
            else:
                mentions.append(f"{n_str}@s.whatsapp.net")
                prefixes.append(f"@{n_str} ")
        mention_prefix = " ".join(prefixes)
    elif mention_type == "all":
        mention_all = True
        mention_prefix = "@all "
        if not participant_jids:
            participant_jids = await fetch_group_participants(client, jid)

    if lines:
        valid_lines = [ln for ln in lines if ln and str(ln).strip()]
        if not valid_lines:
            valid_lines = ["(EMPTY FILE)"]

        line_idx = 0
        count = 0
        failed = 0

        await asyncio.sleep(0.8)

        try:
            while True:
                current_body = ""
                attempts = 0
                while attempts < len(valid_lines):
                    cand = valid_lines[line_idx % len(valid_lines)]
                    line_idx += 1
                    attempts += 1
                    if cand and str(cand).strip():
                        current_body = str(cand).strip()
                        break
                if not current_body:
                    continue

                count += 1
                full_text = mention_prefix + build_caption(header, current_body, last)

                console.print(f"[bold bright_green]📤 SENDING #{count} → {target_u}[/bold bright_green]", soft_wrap=True)
                console.print(Text(f"   {full_text}", style="bright_green"), soft_wrap=True)

                try:
                    success = await send_with_animation(
                        client, jid, full_text, None, None, None, f"#{count}",
                        mentions=mentions, mention_all=mention_all,
                        group_participants=participant_jids
                    )
                except Exception as e:
                    success = False
                    console.print(f"[dim red]⚠ SEND ERROR AUTO-SKIPPED: {e}[/dim red]")

                if not success:
                    failed += 1
                    console.print(f"[bold bright_red]❌ FAILED #{count} (AUTO-SKIP)[/bold bright_red]")

                sline()

                if speed > 0:
                    try:
                        await asyncio.sleep(speed)
                    except asyncio.CancelledError:
                        raise
                    except Exception:
                        pass

        except (KeyboardInterrupt, asyncio.CancelledError):
            print()
            dline()
            try:
                console.print(make_panel(
                    f"[bold bright_yellow]⏹ SENDING STOPPED[/bold bright_yellow]\n"
                    f"[bright_cyan]SENT:[/bright_cyan] [bold bright_green]{count - failed}[/bold bright_green] | "
                    f"[bright_cyan]FAILED:[/bright_cyan] [bold bright_red]{failed}[/bold bright_red] | "
                    f"[bright_cyan]TOTAL:[/bright_cyan] [bold bright_white]{count}[/bold bright_white]",
                    border_style="bright_yellow", title="SUMMARY"))
            except Exception:
                pass
            dline()
        except Exception as e:
            console.print(f"[dim red]⚠ LOOP AUTO-SKIPPED ERROR: {e}[/dim red]")
    else:
        full_text = mention_prefix + build_caption(header, '', last)
        console.print(f"[bold bright_green]📤 SENDING MEDIA → {target_u}[/bold bright_green]", soft_wrap=True)
        if full_text:
            console.print(Text(f"   {full_text}", style="bright_green"), soft_wrap=True)
        try:
            success = await send_with_animation(
                client, jid, full_text,
                payload.get('path'), payload.get('type'), payload.get('mime'), "MEDIA",
                mentions=mentions, mention_all=mention_all,
                group_participants=participant_jids
            )
        except Exception:
            success = False
        if not success:
            console.print(f"[bold bright_red]❌ MEDIA FAILED[/bold bright_red]")
        sline()

# ============================================================
# 18. MAIN MENU
# ============================================================
def build_main_menu_renderable(state):
    status_color = "bright_green" if state.connected else "bright_red"
    status_text = f"CONNECTED ➤ {state.user_name}" if state.connected else "NOT CONNECTED"

    tbl = Table(box=box.SQUARE, show_header=False, show_edge=True,
                border_style="bright_cyan", expand=True, padding=(0, 1))
    tbl.add_column(justify="center", ratio=1)
    tbl.add_column(justify="center", ratio=1)
    tbl.add_column(justify="center", ratio=1)

    tbl.add_row(
        "[bold bright_green]1.[/bold bright_green] [bold bright_white]📱 PAIR WHATSAPP & LOGIN[/bold bright_white]\n[dim bright_white]PAIR WHATSAPP & LOGIN[/dim bright_white]",
        "[bold bright_green]2.[/bold bright_green] [bold bright_white]📤 SEND BULK TO DIRECT NUMBER[/bold bright_white]\n[dim bright_white]SEND BULK TO DIRECT NUMBER[/dim bright_white]",
        "[bold bright_green]3.[/bold bright_green] [bold bright_white]👥 SEND BULK TO WHATSAPP GROUP[/bold bright_white]\n[dim bright_white]SEND BULK TO WHATSAPP GROUP[/dim bright_white]"
    )

    content = Group(
        Align.center(Text("⚡ NADEEM WHATSAPP SENDER v9.8 🔐 ⚡", style="bold bright_magenta")),
        Text.from_markup(f"[bright_cyan]STATUS:-[/bright_cyan] [{status_color}]{status_text.upper()}[/{status_color}]"),
        Text(""),
        tbl,
        Text(""),
        Align.center(Text("💡 TYPE 'Q' OR CTRL+C TO EXIT", style="bold bright_yellow"))
    )

    return Panel(content, title="[bold bright_yellow]⚡ MAIN MENU ⚡[/bold bright_yellow]",
                 border_style="bright_magenta", padding=(0, 1), width=BOX_WIDTH, expand=False)

async def main_menu(state):
    while True:
        try:
            dline()
            menu_lines = capture_and_print(build_main_menu_renderable(state))
            sline()
            choice = stylish_input("SELECT OPTION (1-3)", color="bright_green").lower()
            clear_last_lines(menu_lines + 2)
        except (KeyboardInterrupt, EOFError):
            console.print("\n[bold bright_yellow]👋 EXITING...[/bold bright_yellow]")
            break
        except Exception:
            continue

        if choice == "1":
            try:
                phone = get_phone()
                state.phone = phone
                try:
                    if os.path.isdir(USER_AUTH_DIR):
                        shutil.rmtree(USER_AUTH_DIR, ignore_errors=True)
                    os.makedirs(USER_AUTH_DIR, exist_ok=True)
                except Exception:
                    pass
                client, groups = await connect_whatsapp(phone_number=phone, mode="pair", state=state, auth_dir=USER_AUTH_DIR)
                if client:
                    state.user_name = extract_user_name(client, USER_AUTH_DIR)
                    clear_screen()
                    show_logo(fast=True)
                    console.print("[bold bright_green]✅ WHATSAPP CONNECT SUCCESSFUL[/bold bright_green]")
                    console.print(f"[bold bright_yellow]👤 NAME:[/bold bright_yellow] [bold bright_cyan]{state.user_name}[/bold bright_cyan]")
                    dline()
                    await asyncio.sleep(1.2)
                    clear_screen()
                    show_logo(fast=True)
                else:
                    console.print("[bold bright_red]❌ PAIRING FAILED OR TIMED OUT.[/bold bright_red]")
                    sline()
            except Exception as e:
                console.print(f"[dim red]⚠ AUTO-SKIPPED ERROR: {e}[/dim red]")

        elif choice == "2":
            try:
                if not await auto_ensure_connected(state):
                    continue
                targets = ask_target_numbers()
                header = ask_header_name()
                payload = load_message_payload()
                speed = ask_speed()
                last = ask_last_name()

                for t in targets:
                    jid = f"{t}@s.whatsapp.net"
                    await send_payload_once(state.client, jid, t, header, payload, last, speed)
            except Exception as e:
                console.print(f"[dim red]⚠ AUTO-SKIPPED ERROR: {e}[/dim red]")

        elif choice == "3":
            try:
                if not await auto_ensure_connected(state):
                    continue
                console.print("[bold bright_yellow]⏳ FETCHING ALL WHATSAPP GROUPS...[/bold bright_yellow]", soft_wrap=True)
                neon_spinner("LOADING GROUPS", 1.0)
                groups = await fetch_groups_smart(state.client, state.live_groups)
                if not groups:
                    console.print("[bold red]❌ NO GROUPS FOUND.[/bold red]")
                    sline()
                    continue

                rows = [(str(i), g["name"][:24], g["id"][:28]) for i, g in enumerate(groups, 1)]
                table_lines = capture_and_print(make_table("YOUR WHATSAPP GROUPS",
                    [("#", "dim"), ("GROUP NAME", "bright_cyan"), ("GROUP UID", "bright_green")], rows))
                table_lines += capture_and_print(f"[dim bright_cyan]{LINE}[/dim bright_cyan]")

                selected = None
                while not selected:
                    sel = stylish_input("SELECT GROUP # OR UID (OR 'Q')", color="bright_green")
                    clear_last_lines(table_lines + 1)

                    if sel.lower() == "q":
                        break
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
                        console.print("[bold bright_red]❌ INVALID SELECTION. TRY AGAIN (OR 'Q').[/bold bright_red]")
                        table_lines = capture_and_print(make_table("YOUR WHATSAPP GROUPS",
                            [("#", "dim"), ("GROUP NAME", "bright_cyan"), ("GROUP UID", "bright_green")], rows))
                        table_lines += capture_and_print(f"[dim bright_cyan]{LINE}[/dim bright_cyan]")

                if not selected:
                    continue

                console.print(f"[bold bright_green]✅ GROUP: {str(selected['name']).upper()}[/bold bright_green]")
                sline()

                mention_type, mention_target = ask_mention_target()

                header = ask_header_name()
                payload = load_message_payload()
                speed = ask_speed()
                last = ask_last_name()

                await send_payload_once(
                    state.client, selected["id"], selected["name"],
                    header, payload, last, speed,
                    mention_target=mention_target, mention_type=mention_type,
                    group_participants=selected.get("participants")
                )
            except Exception as e:
                console.print(f"[dim red]⚠ AUTO-SKIPPED ERROR: {e}[/dim red]")

        elif choice == "q":
            console.print("[bold bright_yellow]👋 EXITING... GOODBYE NADEEM![/bold bright_yellow]")
            dline()
            break

        else:
            console.print("[bold bright_red]❌ INVALID OPTION. CHOOSE 1, 2, 3 (Q TO QUIT).[/bold bright_red]")
            sline()

# ============================================================
# 19. MAIN
# ============================================================
async def main():
    state = AppState()
    show_stylish_splash()
    loading_bar("INITIALIZING NADEEM ULTRA SYSTEM", 0.7)
    clear_screen()
    show_logo(fast=True)

    # ADMIN MODE CHECK
    if is_admin_mode():
        console.print("[bold bright_magenta]🔐 ADMIN MODE ACTIVATED[/bold bright_magenta]")
        console.print(f"[dim bright_cyan]ADMIN: +{ADMIN_PHONE}[/dim bright_cyan]")
        dline()
        await admin_panel(state)
        return

    # APPROVAL CHECK (before main menu)
    console.print("[bold bright_yellow]🔐 CHECKING APPROVAL STATUS...[/bold bright_yellow]")
    sline()

    try:
        approved = await user_approval_flow(state)
    except KeyboardInterrupt:
        console.print("\n[bold bright_red]⏹ STOPPED.[/bold bright_red]")
        return
    except Exception as e:
        console.print(f"[bold bright_red]❌ APPROVAL ERROR: {e}[/bold bright_red]")
        return

    if not approved:
        console.print("[bold bright_red]❌ APPROVAL REQUIRED TO USE THIS TOOL.[/bold bright_red]")
        console.print(f"[dim bright_cyan]CONTACT ADMIN: +{ADMIN_PHONE} ({ADMIN_NAME})[/dim bright_cyan]")
        dline()
        return

    # PROCEED TO MAIN MENU
    try:
        await main_menu(state)
    except KeyboardInterrupt:
        console.print("\n[bold bright_red]⏹ STOPPED BY BROKEN NADEEM.[/bold bright_red]")
    except Exception as e:
        console.print(f"[bold bright_red]❌ ERROR: {e}[/bold bright_red]")

if __name__ == "__main__":
    asyncio.run(main())
