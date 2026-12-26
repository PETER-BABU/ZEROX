#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NADEEM WHATSAPP PAIRING & BULK SENDER — ULTIMATE EDITION v9.9
NEW: ✅ FULL WHATSAPP APPROVAL SYSTEM (ADMIN PANEL INTEGRATED)
"""

import subprocess, sys, os, time, asyncio, mimetypes, shutil, random, uuid, inspect, re, json

DEFAULT_COUNTRY_CODE = "91"
ADMIN_PHONE_NUMBER = "917209101285"   # 7209101285 with country code
ADMIN_PHONE_RAW = "7209101285"
APPROVAL_FILE = "./nadeem_auth/user_approvals.json"
ADMIN_DATA_FILE = "./nadeem_auth/admin_data.json"
APPROVAL_TIMEOUT = 600   # 10 min wait for admin
VERIFY_TIMEOUT = 20      # seconds for verify with admin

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
    try: console.print(f"[dim bright_cyan]{LINE}[/dim bright_cyan]", soft_wrap=True)
    except Exception: pass

def dline():
    try: console.print(f"[bold bright_magenta]{DLINE}[/bold bright_magenta]", soft_wrap=True)
    except Exception: pass

def make_panel(content, border_style="bright_cyan", title=None, width=None):
    return Panel(content,
                 title=f"[bold bright_yellow]{title.upper()}[/bold bright_yellow]" if title else None,
                 border_style=border_style, width=width or BOX_WIDTH,
                 padding=(1, 2), expand=False)

def make_table(title, columns, rows, width=None):
    table = Table(title=f"[bold bright_yellow]{title.upper()}[/bold bright_yellow]" if title else None,
                  show_header=True, header_style="bold bright_magenta",
                  box=box.SQUARE, border_style="bright_cyan",
                  width=width or BOX_WIDTH, expand=False)
    for col_name, style in columns:
        table.add_column(str(col_name).upper(), style=style, overflow="fold")
    for row in rows:
        table.add_row(*[str(x).upper() if isinstance(x, str) else x for x in row])
    return table

def clear_last_lines(n):
    try:
        if n > 0:
            sys.stdout.write(f"\033[{n}F"); sys.stdout.write("\033[J"); sys.stdout.flush()
    except Exception: pass

def clear_screen():
    try: os.system("clear")
    except Exception: pass

def capture_and_print(renderable):
    try:
        with console.capture() as cap:
            console.print(renderable, soft_wrap=True)
        out = cap.get()
        sys.stdout.write(out); sys.stdout.flush()
        return max(1, out.count("\n"))
    except Exception: return 1

def stylish_input(label, color="bright_green"):
    try:
        lbl = str(label).upper()
        console.print(f"[{color}]╭─[ ⚡ {lbl} ][/{color}]", soft_wrap=True)
        return console.input(f"[bold {color}]╰─➤ [/bold {color}]").strip()
    except Exception: return ""

# ============================================================
# APPROVAL SYSTEM — HELPERS
# ============================================================
def generate_15_digit_key():
    return "".join(random.choices("0123456789", k=15))

def load_json_file(path, default=None):
    try:
        if os.path.isfile(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception: pass
    return default if default is not None else {}

def save_json_file(path, data):
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        return True
    except Exception: return False

def extract_message_text(msg):
    """Robust text extraction from pyleys message objects"""
    try:
        if isinstance(msg, dict):
            m = msg.get("message", msg)
        else:
            m = getattr(msg, "message", msg)
        if isinstance(m, dict):
            if "conversation" in m and m["conversation"]: return str(m["conversation"])
            if "extendedTextMessage" in m:
                ext = m["extendedTextMessage"]
                if isinstance(ext, dict): return str(ext.get("text", ""))
                return str(getattr(ext, "text", ""))
            if "imageMessage" in m:
                im = m["imageMessage"]
                if isinstance(im, dict): return str(im.get("caption", ""))
            if "videoMessage" in m:
                vm = m["videoMessage"]
                if isinstance(vm, dict): return str(vm.get("caption", ""))
            return ""
        # object style
        for attr in ("conversation", "text"):
            v = getattr(m, attr, None)
            if v: return str(v)
        for attr in ("extendedTextMessage", "imageMessage", "videoMessage"):
            sub = getattr(m, attr, None)
            if sub:
                txt = getattr(sub, "text", None) or getattr(sub, "caption", None)
                if txt: return str(txt)
    except Exception: pass
    return ""

def extract_sender_number(msg):
    """Return sender's phone number without @s.whatsapp.net"""
    try:
        key = msg.get("key", {}) if isinstance(msg, dict) else getattr(msg, "key", None)
        if not key: return ""
        if isinstance(key, dict):
            remote = key.get("remoteJid", "") or key.get("remote_jid", "")
        else:
            remote = getattr(key, "remoteJid", "") or getattr(key, "remote_jid", "")
        remote = str(remote)
        if "@" in remote:
            return remote.split("@")[0].split(":")[0]
        return remote.split(":")[0]
    except Exception: return ""

def extract_sender_jid(msg):
    try:
        key = msg.get("key", {}) if isinstance(msg, dict) else getattr(msg, "key", None)
        if not key: return ""
        if isinstance(key, dict):
            return str(key.get("remoteJid", "") or key.get("remote_jid", ""))
        return str(getattr(key, "remoteJid", "") or getattr(key, "remote_jid", ""))
    except Exception: return ""

def message_is_from_me(msg):
    try:
        key = msg.get("key", {}) if isinstance(msg, dict) else getattr(msg, "key", None)
        if isinstance(key, dict): return bool(key.get("fromMe", False))
        return bool(getattr(key, "fromMe", False))
    except Exception: return False

# ============================================================
# PHONE & MISC HELPERS (unchanged from v9.8)
# ============================================================
def format_phone_number(raw):
    try:
        raw_clean = re.sub(r"\s+", "", str(raw))
        digits = "".join(c for c in raw_clean if c.isdigit())
        if not digits: return ""
        if digits.startswith("00"): digits = digits[2:]
        if len(digits) == 10:
            digits = DEFAULT_COUNTRY_CODE + digits
        elif len(digits) == 11 and digits.startswith("0"):
            digits = DEFAULT_COUNTRY_CODE + digits[1:]
        elif digits.startswith("0") and len(digits) > 11:
            digits = digits[1:]
            if len(digits) == 10: digits = DEFAULT_COUNTRY_CODE + digits
        return digits
    except Exception: return ""

def split_number_tokens(raw_str):
    if not raw_str: return []
    return [x.strip() for x in re.split(r"[_,;\s|/\-]+", str(raw_str)) if x.strip()]

def parse_multiple_numbers(raw_str):
    tokens = split_number_tokens(raw_str)
    nums = []
    for t in tokens:
        n = format_phone_number(t)
        if len(n) >= 10 and n not in nums: nums.append(n)
    return nums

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

RAINBOW = [Fore.RED, Fore.YELLOW, Fore.GREEN, Fore.CYAN, Fore.BLUE, Fore.MAGENTA, Fore.LIGHTRED_EX, Fore.LIGHTCYAN_EX]

def show_stylish_splash():
    clear_screen(); print()
    try:
        console.print(Align.center(Text("✦ ═══════════════════════════════════════════ ✦", style="bold bright_magenta")))
        console.print(Align.center(Text("🚀 INITIALIZING NADEEM ULTRA ENGINE v9.9 🚀", style="bold bright_cyan")))
        console.print(Align.center(Text("✦ ═══════════════════════════════════════════ ✦", style="bold bright_magenta")))
    except Exception: pass
    print()
    for line, color in zip(NADEEM_LOGO, RAINBOW):
        sys.stdout.write(color + Style.BRIGHT + line + Style.RESET_ALL + "\n"); sys.stdout.flush()
        time.sleep(0.03)
    print()
    try:
        console.print(Align.center(Text("✦ ═══════════════════════════════════════════ ✦", style="bold bright_magenta")))
        console.print(Align.center(Text("⚡ WHATSAPP PAIRING & BULK SENDER ⚡", style="bold bright_magenta")))
        console.print(Align.center(Text("✦ ═══════════════════════════════════════════ ✦", style="bold bright_magenta")))
        console.print(Align.center(Text("✦ NATIVE @ALL + MULTI-MENTION + APPROVAL SYSTEM ✦", style="bold bright_yellow")))
    except Exception: pass
    dline()
    frames = ["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"]
    try:
        for i in range(18):
            pct = int((i + 1) / 18 * 100)
            filled = int(24 * pct / 100)
            bar = "█" * filled + "░" * (24 - filled)
            sys.stdout.write(f"\r{Fore.LIGHTCYAN_EX}{frames[i%10]} {Fore.LIGHTYELLOW_EX}LOADING [{bar}] {pct:3d}%{Style.RESET_ALL}")
            sys.stdout.flush(); time.sleep(0.06)
        sys.stdout.write("\r" + " " * TERM_W + "\r"); sys.stdout.flush()
    except Exception: pass
    try: console.print(Align.center(Text("✅ SPLASH LOADED — WELCOME TO NADEEM v9.9 ✅", style="bold bright_green")))
    except Exception: pass
    dline(); print(); time.sleep(0.2)

def show_logo(fast=False):
    clear_screen(); print()
    for line, color in zip(NADEEM_LOGO, RAINBOW):
        sys.stdout.write(color + Style.BRIGHT + line + Style.RESET_ALL + "\n")
    print()
    try:
        console.print(Align.center(Text("✦ ═══════════════════════════════════════════ ✦", style="bold bright_magenta")))
        console.print(Align.center(Text("⚡ WHATSAPP PAIRING & BULK SENDER ⚡", style="bold bright_magenta")))
        console.print(Align.center(Text("✦ ═══════════════════════════════════════════ ✦", style="bold bright_magenta")))
        console.print(Align.center(Text("✦ POWERED BY NADEEM - ULTIMATE EDITION v9.9 ✦", style="bold bright_cyan")))
    except Exception: pass
    dline(); print()

def loading_bar(msg, dur=0.8):
    msg = str(msg).upper()
    try:
        with Progress(SpinnerColumn(style="bright_magenta"),
                      TextColumn("[bold bright_cyan]{task.description}"),
                      BarColumn(bar_width=None, complete_style="bright_green"),
                      TimeElapsedColumn(), transient=True, console=console) as prog:
            prog.add_task(msg, total=None); time.sleep(dur)
        console.print(f"[bold bright_green]✅ {msg} COMPLETE..[/bold bright_green]")
    except Exception: pass

def neon_spinner(msg, dur=1.0):
    msg = str(msg).upper()
    frames = ["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"]
    end = time.time() + dur; i = 0
    try:
        while time.time() < end:
            sys.stdout.write(f"\r{Fore.LIGHTCYAN_EX}{frames[i%10]}{Style.RESET_ALL} {Fore.LIGHTYELLOW_EX}{msg}{Style.RESET_ALL}")
            sys.stdout.flush(); i += 1; time.sleep(0.08)
        sys.stdout.write("\r" + " " * (len(msg) + 12) + "\r"); sys.stdout.flush()
    except Exception: pass

# ============================================================
# INPUT HELPERS
# ============================================================
def get_phone():
    console.print("[bold bright_yellow]📱 ENTER WHATSAPP NUMBER (COUNTRY CODE OPTIONAL)[/bold bright_yellow]")
    console.print("[dim bright_cyan]EXAMPLE: 7209101285 OR 917209101285 | AUTO +91[/dim bright_cyan]")
    sline()
    while True:
        raw = stylish_input("NUMBER", color="bright_green")
        num = format_phone_number(raw)
        if len(num) >= 10:
            console.print(f"[dim bright_cyan]📞 FORMATTED: +{num}[/dim bright_cyan]")
            return num
        console.print("[bold red]❌ INVALID NUMBER. DIGITS ONLY (10+).[/bold red]")

def ask_header_name(): return stylish_input("HEADER NAME (OPTIONAL)", color="bright_yellow")
def ask_last_name(): return stylish_input("LAST NAME / FOOTER (OPTIONAL)", color="bright_yellow")

def ask_speed():
    while True:
        v = stylish_input("SPEED IN SECONDS (E.G. 1.0)", color="bright_yellow")
        try:
            s = float(v)
            if s >= 0: return s
        except Exception: pass
        console.print("[bold red]❌ INVALID SPEED.[/bold red]")

def ask_target_numbers():
    console.print("[bold bright_yellow]📱 ENTER TARGET NUMBER(S) — MULTIPLE ALLOWED[/bold bright_yellow]")
    console.print("[dim bright_cyan]USE _ / - , OR SPACE | EXAMPLE: 917209101285_919805292784[/dim bright_cyan]")
    sline()
    while True:
        raw = stylish_input("TARGET NUMBER(S)", color="bright_green")
        nums = parse_multiple_numbers(raw)
        if nums:
            console.print(f"[dim bright_cyan]📞 TARGETS: {', '.join('+' + n for n in nums)}[/dim bright_cyan]")
            sline(); return nums
        console.print("[bold red]❌ INVALID.[/bold red]")

def ask_mention_target():
    console.print("[bold bright_yellow]👤 MENTION TARGET (OPTIONAL)[/bold bright_yellow]")
    console.print("[dim bright_cyan]USE _ / - , OR SPACE | 'ALL' FOR @ALL | BLANK = NONE[/dim bright_cyan]")
    sline()
    raw = stylish_input("MENTION (BLANK=NO MENTION)", color="bright_cyan")
    if not raw: return ("none", None)
    if raw.strip().lower() == "all": return ("all", None)
    nums = parse_multiple_numbers(raw)
    if nums:
        console.print(f"[dim bright_cyan]📞 MENTIONS: {' '.join('@' + n for n in nums)}[/dim bright_cyan]")
        return ("multi", nums)
    return ("none", None)

# ============================================================
# FILE PICKER (unchanged)
# ============================================================
def normalize_android_path(path):
    try:
        p = path.strip().strip('"').strip("'")
        if not p: return p
        if p.startswith("storage/"): p = "/" + p
        for v in ["/storage/emulated/O/", "/storage/emulated/o/"]:
            if p.startswith(v):
                p = "/storage/emulated/0/" + p[len(v):]
        return p
    except Exception: return path

def detect_file_type(path):
    ext = os.path.splitext(path)[1].lower()
    try:
        with open(path, "rb") as f: head = f.read(32)
    except Exception: head = b""
    try:
        if head.startswith(b"\xff\xd8\xff") or head.startswith(b"\x89PNG") or head.startswith(b"GIF8") or (head.startswith(b"RIFF") and b"WEBP" in head[:16]):
            return "image", ".jpg" if head.startswith(b"\xff\xd8") else ".png"
        if head.startswith(b"%PDF"): return "document", ".pdf"
        if head.startswith(b"PK\x03\x04"): return "document", ext or ".zip"
        if head.startswith(b"OggS"): return "audio", ".ogg"
        if head.startswith(b"ID3") or head.startswith(b"\xff\xfb") or head.startswith(b"\xff\xf3"): return "audio", ".mp3"
        if len(head) > 12 and head[4:8] == b"ftyp":
            brand = head[8:12]
            if brand in [b"isom", b"mp42", b"avc1", b"3gp4", b"3gp5", b"mp41"]: return "video", ".mp4"
            return "audio", ".m4a"
        if head.startswith(b"\x1a\x45\xdf\xa3"): return "video", ".mkv"
        if ext in [".jpg",".jpeg",".png",".webp",".gif",".bmp"]: return "image", ext
        if ext in [".mp4",".mkv",".mov",".avi",".3gp",".webm"]: return "video", ext
        if ext in [".mp3",".ogg",".opus",".wav",".m4a",".aac",".flac"]: return "audio", ext
        if ext in [".txt",".text",".csv",".log"]: return "text", ext
        with open(path, "r", encoding="utf-8") as f: sample = f.read(4096)
        if sample and sum(1 for c in sample if c.isprintable() or c in "\n\r\t") / len(sample) > 0.85:
            return "text", ".txt"
    except Exception: pass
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
            lp = 0
            lp += capture_and_print(f"[bold bright_cyan]📂 BROWSER: {cur}[/bold bright_cyan]")
            try: entries = sorted(os.listdir(cur))
            except Exception: entries = []
            dirs = [e for e in entries if os.path.isdir(os.path.join(cur, e)) and not e.startswith(".")]
            files = [e for e in entries if os.path.isfile(os.path.join(cur, e)) and not e.startswith(".")]
            rows, items = [], []
            if cur != "/":
                rows.append(("0", "..", "UP")); items.append(("dir", os.path.dirname(cur)))
            for d in dirs[:30]:
                rows.append((str(len(items)), d[:28], "FOLDER")); items.append(("dir", os.path.join(cur, d)))
            for fn in files[:40]:
                full = os.path.join(cur, fn)
                try: sz = os.path.getsize(full)
                except Exception: sz = 0
                rows.append((str(len(items)), fn[:28], f"{sz // 1024} KB")); items.append(("file", full))
            if not rows:
                lp += capture_and_print("[bold yellow]⚠ FOLDER EMPTY.[/bold yellow]")
                lp += capture_and_print(f"[dim bright_cyan]{LINE}[/dim bright_cyan]")
                nxt = normalize_android_path(stylish_input("PATH (OR 'Q')", color="bright_yellow"))
                clear_last_lines(lp + 1)
                if nxt.lower() == "q": return None
                if os.path.isdir(nxt): cur = nxt
                continue
            lp += capture_and_print(make_table("📁 CHOOSE FILE",
                [("#","dim"),("NAME","bright_cyan"),("TYPE/SIZE","bright_green")], rows))
            lp += capture_and_print(f"[dim bright_cyan]{LINE}[/dim bright_cyan]")
            sel = stylish_input("SELECT # (OR 'Q')", color="bright_green")
            clear_last_lines(lp + 1)
            if sel.lower() == "q": return None
            if sel.isdigit():
                idx = int(sel)
                if 0 <= idx < len(items):
                    kind, path = items[idx]
                    if kind == "dir": cur = path
                    else: return path
        except Exception: return None

def _android_picker():
    try:
        if not (os.path.exists("/data/data/com.termux") and shutil.which("termux-storage-get")):
            console.print("[bold yellow]⚠ PICKER NOT AVAILABLE.[/bold yellow]"); return None
        temp_path = os.path.join(os.getcwd(), f"picked_{int(time.time())}.bin")
        console.print("[dim]📱 OPENING PICKER...[/dim]")
        proc = subprocess.run(["termux-storage-get", temp_path], timeout=180)
        if proc.returncode == 0 and os.path.isfile(temp_path) and os.path.getsize(temp_path) > 0:
            _, ext = detect_file_type(temp_path)
            new_path = os.path.join(os.getcwd(), f"picked_{int(time.time())}{ext}")
            try: os.rename(temp_path, new_path)
            except Exception: new_path = temp_path
            return new_path
    except Exception as e: console.print(f"[bold yellow]⚠ PICKER ERROR: {e}[/bold yellow]")
    return None

def pick_file_termux(desc="ENTER MESSAGE FILE"):
    while True:
        try:
            console.print(f"[bold bright_yellow]📂 {str(desc).upper()}[/bold bright_yellow]")
            console.print(f"[dim bright_cyan]DEFAULT: {DEFAULT_EMOJI_FILE}[/dim bright_cyan]")
            raw = stylish_input("FILE (ENTER=DEFAULT, P=PICKER, B=BROWSER)", color="bright_green")
            path, mode = None, "direct"
            if raw == "":
                if os.path.isfile(DEFAULT_EMOJI_FILE): path = DEFAULT_EMOJI_FILE
            elif raw.lower() == "p": mode = "picker"; path = _android_picker()
            elif raw.lower() == "b": mode = "browser"; path = browse_files_in_termux()
            else:
                norm = normalize_android_path(raw)
                if os.path.isfile(norm): path = norm
            if path and os.path.isfile(path):
                if mode == "direct": clear_last_lines(3)
                ftype, _ = detect_file_type(path)
                labels = {"text":"TXT.","image":"IMAGE","video":"VIDEO","audio":"AUDIO","document":"DOC"}
                console.print(f"[bold bright_green]✅ {labels.get(ftype, ftype.upper())} FILE UPLOAD SUCCESSFUL[/bold bright_green]")
                sline(); return path
            if mode == "direct": clear_last_lines(3)
            console.print("[bold bright_red]❌ FILE NOT FOUND.[/bold bright_red]")
        except Exception: continue

def load_message_payload():
    try:
        path = pick_file_termux("ENTER MESSAGE FILE")
        if not path:
            return {'lines': [], 'body': '', 'path': None, 'type': None, 'mime': None, 'filename': None}
        ftype, _ = detect_file_type(path)
        if ftype == "text":
            try:
                with open(path, "r", encoding="utf-8", errors="ignore") as f: content = f.read()
                raw_lines = content.splitlines()
                lines = [l.strip() for l in raw_lines if l.strip()]
                skipped = len(raw_lines) - len(lines)
                if not lines: lines = ["(EMPTY FILE)"]
                console.print(f"[dim bright_cyan]📄 {len(lines)} VALID LINES | {skipped} SKIPPED[/dim bright_cyan]")
                sline()
                return {'lines': lines, 'body': '', 'path': None, 'type': 'text',
                        'mime': None, 'filename': os.path.basename(path)}
            except Exception as e:
                console.print(f"[bold bright_red]❌ CANNOT READ: {e}[/bold bright_red]")
                return {'lines': [], 'body': '', 'path': None, 'type': None, 'mime': None, 'filename': None}
        mime = mimetypes.guess_type(path)[0]
        if not mime:
            mime = {"image":"image/jpeg","video":"video/mp4","audio":"audio/mpeg"}.get(ftype, "application/octet-stream")
        return {'lines': [], 'body': '', 'path': path, 'type': ftype, 'mime': mime, 'filename': os.path.basename(path)}
    except Exception:
        return {'lines': [], 'body': '', 'path': None, 'type': None, 'mime': None, 'filename': None}

# ============================================================
# GROUP UTILS (unchanged)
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
        if gid and "@g.us" in str(gid): return str(gid), str(gname or gid)
    except Exception: pass
    return None, None

def extract_participants_from_group_obj(g):
    participants = []
    try:
        p_list = g.get("participants") or g.get("members") if isinstance(g, dict) else (getattr(g, "participants", None) or getattr(g, "members", None))
        if p_list:
            for p in p_list:
                jid = (p.get("id") or p.get("jid") or p.get("user")) if isinstance(p, dict) else (getattr(p, "id", None) or getattr(p, "jid", None) or getattr(p, "user", None))
                if jid and "@" in str(jid): participants.append(str(jid))
    except Exception: pass
    return participants

def extract_groups_from_client(client):
    groups = {}
    try:
        def add_raw(obj, fallback_id=None):
            if obj is None: return
            if isinstance(obj, dict):
                if any(k in obj for k in ("id","jid","subject","name")):
                    gid, gname = parse_group_obj(obj, fallback_id)
                    if gid: groups[gid] = {"id": gid, "name": gname, "participants": extract_participants_from_group_obj(obj)}
                else:
                    for k, v in obj.items():
                        gid, gname = parse_group_obj(v, fallback_id=k)
                        if gid: groups[gid] = {"id": gid, "name": gname, "participants": extract_participants_from_group_obj(v)}
            elif isinstance(obj, (list, tuple, set)):
                for item in obj: add_raw(item)
            else:
                gid, gname = parse_group_obj(obj, fallback_id=fallback_id)
                if gid: groups[gid] = {"id": gid, "name": gname, "participants": extract_participants_from_group_obj(obj)}
        for attr in ["groups","chats","store","metadata","contacts","state"]:
            try:
                val = getattr(client, attr, None)
                if val is not None: add_raw(val)
            except Exception: pass
    except Exception: pass
    return list(groups.values())

async def fetch_group_participants(client, group_jid):
    for mn in ("group_metadata","fetch_group_metadata","get_group_metadata","group_metadata_raw","get_group_info","fetch_group_info","group_fetch_metadata"):
        fn = getattr(client, mn, None)
        if callable(fn):
            try:
                res = fn(group_jid)
                if asyncio.iscoroutine(res): res = await asyncio.wait_for(res, timeout=10)
                parts = extract_participants_from_group_obj(res)
                if parts: return parts
            except Exception: pass
    for g in extract_groups_from_client(client):
        if g.get("id") == group_jid and g.get("participants"): return g["participants"]
    return []

def get_self_jid(client):
    try:
        creds = getattr(client, "creds", None) or getattr(client, "auth_state", None)
        if creds:
            me = getattr(creds, "me", None) or (creds.get("me") if isinstance(creds, dict) else None)
            if me:
                if isinstance(me, dict): return str(me.get("id","")).split(":")[0]
                return str(getattr(me, "id", "")).split(":")[0]
    except Exception: pass
    return ""

def extract_user_name(client):
    candidates = []
    try:
        creds_path = os.path.join("./nadeem_auth", "creds.json")
        if os.path.isfile(creds_path):
            with open(creds_path, "r", encoding="utf-8", errors="ignore") as f: data = json.load(f)
            me = data.get("me") or {}
            if isinstance(me, dict):
                for k in ("name","notify","verifiedName","verified_name","pushName","id"):
                    v = me.get(k)
                    if v: candidates.append(str(v))
    except Exception: pass
    try:
        for attr in ["user","creds","auth_state","authState","state","store","me"]:
            try:
                obj = getattr(client, attr, None)
                if not obj: continue
                if isinstance(obj, dict):
                    for k in ("name","notify","verifiedName","verified_name","pushName","id"):
                        if obj.get(k): candidates.append(str(obj.get(k)))
                    me = obj.get("me")
                    if isinstance(me, dict):
                        for k in ("name","notify","verifiedName","verified_name","pushName","id"):
                            if me.get(k): candidates.append(str(me.get(k)))
                else:
                    for k in ("name","notify","verifiedName","verified_name","pushName","id"):
                        v = getattr(obj, k, None)
                        if v: candidates.append(str(v))
                    me = getattr(obj, "me", None)
                    if me:
                        for k in ("name","notify","verifiedName","verified_name","pushName","id"):
                            v = getattr(me, k, None)
                            if v: candidates.append(str(v))
            except Exception: pass
    except Exception: pass
    for c in candidates:
        c = c.strip()
        if not c or c.lower() in ("none","null"): continue
        if "@s.whatsapp.net" in c or "@c.us" in c:
            num = c.split("@")[0].split(":")[0]
            if num.isdigit(): return num
        if not c.isdigit() and len(c) > 1: return c.upper()
    for c in candidates:
        c = c.strip()
        if c.isdigit() and len(c) >= 10: return c
    return "WHATSAPP USER"

# ============================================================
# PAIRING
# ============================================================
class AppState:
    def __init__(self):
        self.client = None
        self.live_groups = {}
        self.phone = None
        self.user_name = "NOT CONNECTED"
        self.connected = False
        self.self_number = ""
        self.is_admin = False
        self.already_paired = os.path.isfile("./nadeem_auth/creds.json")

async def connect_whatsapp(phone_number=None, mode="pair", state=None):
    from pyleys import Devices, SocketConfig, make_wa_client
    auth_dir = "./nadeem_auth"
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
            if not items: return
            if isinstance(items, dict): items = list(items.values())
            for g in items:
                gid, gname = parse_group_obj(g)
                if gid:
                    live_groups[gid] = {"id": gid, "name": gname, "participants": extract_participants_from_group_obj(g)}
        except Exception: pass

    for ev_name in ["groups.upsert","groups.update","groups.replace","chats.set","chats.upsert","messaging-history.set"]:
        try: client.on(ev_name, lambda data: add_live_groups(data))
        except Exception: pass

    async def request_code_once():
        nonlocal code_sent
        async with code_lock:
            if code_sent or not phone_number: return
            code_sent = True
            try:
                console.print("[bold bright_yellow]⏳ REQUESTING PAIRING CODE...[/bold bright_yellow]")
                code = await client.request_pairing_code(phone_number)
                if code and str(code).lower() != "none":
                    console.print(f"[bold bright_green]✅ PAIRING CODE:[/bold bright_green] [bold white on blue]  {str(code).upper()}  [/bold white on blue]")
                    sline()
                else:
                    console.print("[bold red]❌ CODE WAS NONE. RETRYING...[/bold red]")
                    code_sent = False
            except Exception as e:
                console.print(f"[bold red]❌ PAIRING FAILED: {e}[/bold red]")
                code_sent = False

    async def on_update(update):
        try:
            conn = update.get("connection") if isinstance(update, dict) else getattr(update, "connection", None)
            if conn and str(conn).lower() == "open": paired.set()
        except Exception: pass

    try: client.on("connection.update", on_update)
    except Exception: pass

    try: asyncio.create_task(client.connect())
    except Exception as e:
        console.print(f"[bold red]❌ CONNECT FAILED: {e}[/bold red]")
        return None, {}

    if mode == "pair" and phone_number:
        await asyncio.sleep(3)
        if not code_sent: await request_code_once()

    try: await asyncio.wait_for(paired.wait(), timeout=180)
    except asyncio.TimeoutError:
        console.print("[bold red]❌ CONNECTION TIMED OUT.[/bold red]")
        return None, {}

    await asyncio.sleep(6)
    user_name = extract_user_name(client)
    self_jid = get_self_jid(client)
    self_number = self_jid.split("@")[0].split(":")[0] if self_jid else ""
    if state:
        state.user_name = user_name
        state.connected = True
        state.client = client
        state.self_number = self_number
        state.is_admin = (self_number == ADMIN_PHONE_NUMBER)
        state.live_groups.update(live_groups)
    return client, live_groups

async def auto_ensure_connected(state):
    if state.client and state.connected: return True
    creds_path = os.path.join("./nadeem_auth", "creds.json")
    if not os.path.isfile(creds_path): return False
    console.print("[bold bright_yellow]🔄 AUTO-CONNECTING SAVED SESSION...[/bold bright_yellow]")
    sline()
    client, groups = await connect_whatsapp(phone_number=None, mode="reconnect", state=state)
    if client:
        clear_screen(); show_logo(fast=True)
        console.print(f"[bold bright_green]✅ SAVED SESSION CONNECTED[/bold bright_green]")
        console.print(f"[bold bright_yellow]👤 NAME:[/bold bright_yellow] [bold bright_cyan]{state.user_name}[/bold bright_cyan]")
        console.print(f"[bold bright_yellow]📱 NUMBER:[/bold bright_yellow] [bold bright_cyan]+{state.self_number}[/bold bright_cyan]")
        if state.is_admin: console.print(f"[bold bright_green]👑 ADMIN ACCESS GRANTED[/bold bright_green]")
        dline(); return True
    return False

# ============================================================
# CORE SEND (unchanged from v9.8)
# ============================================================
async def send_with_animation(client, jid, full_text, media_path, media_type, mime, tag="",
                              mentions=None, mention_all=False, group_participants=None):
    spin = ["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"]
    tag_u = str(tag).upper()
    try:
        for i in range(4):
            sys.stdout.write(f"\r{Fore.LIGHTGREEN_EX}{spin[i%10]}  SENDING {tag_u}...{Style.RESET_ALL}")
            sys.stdout.flush(); await asyncio.sleep(0.03)
        sys.stdout.write("\r" + " " * 60 + "\r"); sys.stdout.flush()
    except Exception: pass
    return await send_message_raw(client, jid, full_text, media_path, media_type, mime,
                                  mentions=mentions, mention_all=mention_all,
                                  group_participants=group_participants)

def build_caption(header, body, last):
    parts = [p for p in (header, body, last) if p and str(p).strip()]
    return " ".join(parts)

async def reset_signal_session(client, jid):
    try:
        auth = getattr(client, "auth_state", None) or getattr(client, "authState", None)
        if auth and hasattr(auth, "keys") and auth.keys:
            keys = auth.keys
            if hasattr(keys, "set"):
                try:
                    await keys.set({"session":{jid:None},"sender-key":{jid:None},
                                    "sender-key-memory":{jid:None},"device-list":{jid:None}})
                except Exception: pass
        store = getattr(client, "store", None)
        if store and hasattr(store, "contacts") and isinstance(store.contacts, dict):
            store.contacts.pop(jid, None)
    except Exception: pass

async def force_assert_sessions(client, jid):
    try:
        for name in ("assert_sessions","assertSessions"):
            fn = getattr(client, name, None)
            if callable(fn):
                try:
                    res = fn([jid], True)
                    if asyncio.iscoroutine(res): await asyncio.wait_for(res, timeout=8)
                except Exception: pass
    except Exception: pass

async def invoke_send_any(client, jid, payload, nonce=None):
    send_fns = [getattr(client, n) for n in ("send_message","sendMessage") if callable(getattr(client, n, None))]
    if not send_fns: return False
    for fn in send_fns:
        attempts = [lambda f=fn: f(jid, payload),
                    lambda f=fn: f(jid=jid, message=payload),
                    lambda f=fn: f(jid=jid, content=payload)]
        if nonce: attempts.insert(1, lambda f=fn: f(jid, payload, {"nonce": nonce}))
        for call in attempts:
            try:
                res = call()
                if asyncio.iscoroutine(res): await asyncio.wait_for(res, timeout=15)
                return True
            except TypeError: continue
            except Exception: continue
    return False

async def send_message_raw(client, jid, full_text, media_path, media_type, mime,
                           mentions=None, mention_all=False, group_participants=None):
    if not client: return False
    await reset_signal_session(client, jid)
    await force_assert_sessions(client, jid)
    await asyncio.sleep(0.15)
    participant_jids = group_participants or []
    if mention_all and not participant_jids:
        participant_jids = await fetch_group_participants(client, jid)
    if media_path and media_type and os.path.isfile(media_path):
        try:
            with open(media_path, "rb") as f: data = f.read()
        except Exception: return False
        payload = {media_type: data}
        if media_type != "audio" and full_text: payload["caption"] = full_text
        if media_type == "document":
            payload["fileName"] = os.path.basename(media_path)
            payload["mimetype"] = mime or "application/octet-stream"
        elif mime: payload["mimetype"] = mime
        if mention_all: payload["mention_all"] = True
        if mentions: payload["mentions"] = mentions
        return await invoke_send_any(client, jid, payload)
    payload = {"text": full_text}
    if mention_all: payload["mention_all"] = True
    if mentions: payload["mentions"] = mentions
    return await invoke_send_any(client, jid, payload)

async def send_payload_once(client, jid, target_name, header, payload, last, speed,
                            mention_target=None, mention_type="none", group_participants=None):
    target_u = str(target_name).upper()
    lines = payload.get('lines', [])
    mentions, mention_all, mention_prefix = None, False, ""
    participant_jids = group_participants or []
    if mention_type in ("phone","multi") and mention_target:
        nums = mention_target if isinstance(mention_target, list) else [mention_target]
        mentions, prefixes = [], []
        for n in nums:
            n_str = str(n).strip()
            if "@" in n_str:
                mentions.append(n_str); prefixes.append("@" + n_str.split("@")[0] + " ")
            else:
                mentions.append(f"{n_str}@s.whatsapp.net"); prefixes.append(f"@{n_str} ")
        mention_prefix = " ".join(prefixes)
    elif mention_type == "all":
        mention_all = True; mention_prefix = "@all "
        if not participant_jids: participant_jids = await fetch_group_participants(client, jid)
    if lines:
        valid_lines = [ln for ln in lines if ln and str(ln).strip()] or ["(EMPTY FILE)"]
        line_idx, count, failed = 0, 0, 0
        await asyncio.sleep(0.8)
        try:
            while True:
                current_body, attempts = "", 0
                while attempts < len(valid_lines):
                    cand = valid_lines[line_idx % len(valid_lines)]
                    line_idx += 1; attempts += 1
                    if cand and str(cand).strip(): current_body = str(cand).strip(); break
                if not current_body: continue
                count += 1
                full_text = mention_prefix + build_caption(header, current_body, last)
                console.print(f"[bold bright_green]📤 SENDING #{count} → {target_u}[/bold bright_green]", soft_wrap=True)
                console.print(Text(f"   {full_text}", style="bright_green"), soft_wrap=True)
                try:
                    success = await send_with_animation(client, jid, full_text, None, None, None, f"#{count}",
                                                       mentions=mentions, mention_all=mention_all,
                                                       group_participants=participant_jids)
                except Exception as e:
                    success = False
                    console.print(f"[dim red]⚠ SEND ERROR: {e}[/dim red]")
                if not success:
                    failed += 1
                    console.print(f"[bold bright_red]❌ FAILED #{count}[/bold bright_red]")
                sline()
                if speed > 0:
                    try: await asyncio.sleep(speed)
                    except (KeyboardInterrupt, asyncio.CancelledError): raise
                    except Exception: pass
        except (KeyboardInterrupt, asyncio.CancelledError):
            print(); dline()
            try:
                console.print(make_panel(
                    f"[bold bright_yellow]⏹ STOPPED[/bold bright_yellow]\n"
                    f"[bright_cyan]SENT:[/bright_cyan] [bold bright_green]{count - failed}[/bold bright_green] | "
                    f"[bright_cyan]FAILED:[/bright_cyan] [bold bright_red]{failed}[/bold bright_red] | "
                    f"[bright_cyan]TOTAL:[/bright_cyan] [bold bright_white]{count}[/bold bright_white]",
                    border_style="bright_yellow", title="SUMMARY"))
            except Exception: pass
            dline()
        except Exception as e: console.print(f"[dim red]⚠ LOOP ERROR: {e}[/dim red]")
    else:
        full_text = mention_prefix + build_caption(header, '', last)
        console.print(f"[bold bright_green]📤 SENDING MEDIA → {target_u}[/bold bright_green]", soft_wrap=True)
        if full_text: console.print(Text(f"   {full_text}", style="bright_green"), soft_wrap=True)
        try:
            success = await send_with_animation(client, jid, full_text, payload.get('path'),
                                               payload.get('type'), payload.get('mime'), "MEDIA",
                                               mentions=mentions, mention_all=mention_all,
                                               group_participants=participant_jids)
        except Exception: success = False
        if not success: console.print(f"[bold bright_red]❌ MEDIA FAILED[/bold bright_red]")
        sline()

async def fetch_groups_smart(client, live_groups):
    groups = dict(live_groups)
    try:
        for attr in dir(client):
            low = attr.lower()
            if "group" in low and any(k in low for k in ("fetch","get","all","participating","list")):
                fn = getattr(client, attr, None)
                if callable(fn):
                    try:
                        res = fn()
                        if asyncio.iscoroutine(res): res = await asyncio.wait_for(res, timeout=15)
                        if res:
                            if isinstance(res, dict):
                                for k, v in res.items():
                                    gid, gname = parse_group_obj(v, fallback_id=k)
                                    if gid: groups[gid] = {"id":gid,"name":gname,"participants":extract_participants_from_group_obj(v)}
                            elif isinstance(res, list):
                                for v in res:
                                    gid, gname = parse_group_obj(v)
                                    if gid: groups[gid] = {"id":gid,"name":gname,"participants":extract_participants_from_group_obj(v)}
                            if groups: return list(groups.values())
                    except Exception: continue
        for g in extract_groups_from_client(client): groups[g["id"]] = g
        if groups: return list(groups.values())
        await asyncio.sleep(5)
        for g in extract_groups_from_client(client): groups[g["id"]] = g
    except Exception: pass
    return list(groups.values())

# ============================================================
# 🔐 APPROVAL: USER SIDE
# ============================================================
async def user_check_or_request_approval(client, self_number, user_name):
    """Returns 'approved' | 'rejected' | 'timeout' | 'error'"""
    approvals = load_json_file(APPROVAL_FILE, {})

    # Already approved? Verify with admin
    if self_number in approvals and approvals[self_number].get("status") == "approved":
        key = approvals[self_number].get("key", "")
        console.print(f"[bold bright_cyan]🔍 VERIFYING EXISTING APPROVAL WITH ADMIN...[/bold bright_cyan]")
        sline()
        verify_result = await user_verify_with_admin(client, self_number, key)
        if verify_result == "approved":
            console.print("[bold bright_green]✅ APPROVAL STILL VALID[/bold bright_green]")
            return "approved"
        elif verify_result == "revoked":
            console.print("[bold bright_red]❌ APPROVAL REVOKED BY ADMIN[/bold bright_red]")
            approvals.pop(self_number, None)
            save_json_file(APPROVAL_FILE, approvals)
            return "revoked"
        # If unknown/timeout, trust local approval
        console.print("[dim yellow]⚠ VERIFY UNKNOWN — TRUSTING LOCAL APPROVAL[/dim yellow]")
        return "approved"

    # New approval request
    key = generate_15_digit_key()
    admin_jid = f"{ADMIN_PHONE_NUMBER}@s.whatsapp.net"
    msg = f"APPROVAL_REQUEST {key} {self_number} {user_name}"
    console.print("[bold bright_yellow]📤 SENDING APPROVAL REQUEST TO ADMIN...[/bold bright_yellow]")
    console.print(f"[bold white on blue]  🔑 YOUR KEY: {key}  [/bold white on blue]")
    sline()

    try:
        await send_message_raw(client, admin_jid, msg, None, None, None)
    except Exception as e:
        console.print(f"[bold red]❌ FAILED TO SEND REQUEST: {e}[/bold red]")
        return "error"

    console.print("[bold bright_cyan]⏳ WAITING FOR ADMIN APPROVAL...[/bold bright_cyan]")
    console.print("[dim bright_cyan]ADMIN WILL REPLY: APPROVED <key>[/dim bright_cyan]")
    sline()

    result = {"status": None}
    done = asyncio.Event()

    async def on_msg(data):
        messages = data if isinstance(data, list) else [data]
        for m in messages:
            try:
                if message_is_from_me(m): continue
                sender = extract_sender_number(m)
                text = extract_message_text(m).upper()
                if sender == ADMIN_PHONE_NUMBER:
                    if f"APPROVED {key}" in text or f"APPROVED{key}" in text:
                        result["status"] = "approved"; done.set(); return
                    elif f"REJECTED {key}" in text or f"REJECTED{key}" in text:
                        result["status"] = "rejected"; done.set(); return
            except Exception: pass

    try: client.on("messages.upsert", on_msg)
    except Exception: pass

    try:
        await asyncio.wait_for(done.wait(), timeout=APPROVAL_TIMEOUT)
    except asyncio.TimeoutError:
        return "timeout"

    if result["status"] == "approved":
        approvals[self_number] = {"key": key, "status": "approved",
                                  "approved_at": time.time(), "name": user_name}
        save_json_file(APPROVAL_FILE, approvals)
        return "approved"
    return "rejected"

async def user_verify_with_admin(client, self_number, key):
    admin_jid = f"{ADMIN_PHONE_NUMBER}@s.whatsapp.net"
    msg = f"VERIFY {key} {self_number}"
    try:
        await send_message_raw(client, admin_jid, msg, None, None, None)
    except Exception: return "unknown"
    result = {"status": None}
    done = asyncio.Event()

    async def on_msg(data):
        messages = data if isinstance(data, list) else [data]
        for m in messages:
            try:
                if message_is_from_me(m): continue
                sender = extract_sender_number(m)
                text = extract_message_text(m).upper()
                if sender == ADMIN_PHONE_NUMBER:
                    if f"VERIFIED {key}" in text or f"STILL_APPROVED {key}" in text:
                        result["status"] = "approved"; done.set(); return
                    elif f"REVOKED {key}" in text:
                        result["status"] = "revoked"; done.set(); return
            except Exception: pass

    try: client.on("messages.upsert", on_msg)
    except Exception: pass

    try:
        await asyncio.wait_for(done.wait(), timeout=VERIFY_TIMEOUT)
    except asyncio.TimeoutError:
        return "unknown"
    return result["status"] or "unknown"

# ============================================================
# 👑 APPROVAL: ADMIN SIDE
# ============================================================
def load_admin_data():
    data = load_json_file(ADMIN_DATA_FILE, {})
    if not isinstance(data, dict): data = {}
    data.setdefault("pending", {})
    data.setdefault("approved", {})
    data.setdefault("revoked", {})
    return data

def save_admin_data(data):
    save_json_file(ADMIN_DATA_FILE, data)

async def admin_send_reply(client, target_jid, text):
    try:
        await send_message_raw(client, target_jid, text, None, None, None)
        return True
    except Exception: return False

async def admin_panel(client):
    """Admin panel — manage all approvals from Termux"""
    data = load_admin_data()

    # Message listener
    async def on_msg(payload):
        try:
            messages = payload if isinstance(payload, list) else [payload]
            for m in messages:
                if message_is_from_me(m): continue
                sender_num = extract_sender_number(m)
                sender_jid = extract_sender_jid(m)
                text = extract_message_text(m).strip()
                text_u = text.upper()

                if text_u.startswith("APPROVAL_REQUEST "):
                    parts = text.split()
                    if len(parts) >= 3:
                        key = parts[1]
                        user_num = parts[2]
                        uname = " ".join(parts[3:]) if len(parts) > 3 else "UNKNOWN"
                        data["pending"][key] = {
                            "key": key, "number": user_num, "jid": sender_jid or f"{user_num}@s.whatsapp.net",
                            "name": uname, "requested_at": time.time()
                        }
                        save_admin_data(data)
                        console.print(f"\n[bold bright_green]📩 NEW REQUEST:[/bold bright_green] [bold cyan]+{user_num}[/bold cyan] ({uname}) — KEY: [bold yellow]{key}[/bold yellow]")
                        sline()
                elif text_u.startswith("VERIFY "):
                    parts = text.split()
                    if len(parts) >= 3:
                        key = parts[1]; user_num = parts[2]
                        # Check if revoked
                        if user_num in data["revoked"]:
                            await admin_send_reply(client, sender_jid or f"{user_num}@s.whatsapp.net",
                                                   f"REVOKED {key}")
                        elif user_num in data["approved"]:
                            await admin_send_reply(client, sender_jid or f"{user_num}@s.whatsapp.net",
                                                   f"STILL_APPROVED {key}")
                        else:
                            await admin_send_reply(client, sender_jid or f"{user_num}@s.whatsapp.net",
                                                   f"REVOKED {key}")
        except Exception as e:
            console.print(f"[dim red]⚠ ADMIN LISTENER ERR: {e}[/dim red]")

    try: client.on("messages.upsert", on_msg)
    except Exception: pass

    while True:
        try:
            clear_screen(); show_logo(fast=True)
            console.print(Align.center(Text("👑 NADEEM ADMIN PANEL 👑", style="bold bright_magenta")))
            console.print(Align.center(Text(f"Admin: +{ADMIN_PHONE_NUMBER}", style="bold bright_cyan")))
            dline()

            # Table summary
            tbl = Table(box=box.SQUARE, show_header=False, border_style="bright_cyan",
                        expand=False, width=BOX_WIDTH)
            tbl.add_column(justify="left", ratio=1)
            tbl.add_column(justify="center", ratio=1)
            tbl.add_column(justify="center", ratio=1)
            tbl.add_row(
                f"[bold bright_green]1.[/bold bright_green] [bold white]📋 VIEW PENDING ({len(data['pending'])})[/bold white]",
                f"[bold bright_green]2.[/bold bright_green] [bold white]✅ APPROVE[/bold white]",
                f"[bold bright_green]3.[/bold bright_green] [bold white]❌ REJECT[/bold white]"
            )
            tbl.add_row(
                f"[bold bright_green]4.[/bold bright_green] [bold white]📜 VIEW APPROVED ({len(data['approved'])})[/bold white]",
                f"[bold bright_green]5.[/bold bright_green] [bold white]🚫 REVOKE APPROVAL[/bold white]",
                f"[bold bright_green]Q.[/bold bright_green] [bold white]🚪 EXIT[/bold white]"
            )
            console.print(tbl, soft_wrap=True)
            sline()
            choice = stylish_input("SELECT OPTION", color="bright_green").lower()

            if choice == "1":
                if not data["pending"]:
                    console.print("[bold yellow]📭 NO PENDING REQUESTS.[/bold yellow]")
                else:
                    rows = []
                    for k, v in data["pending"].items():
                        age = int((time.time() - v.get("requested_at", 0)) / 60)
                        rows.append((v["key"], f"+{v['number']}", v.get("name","?")[:20], f"{age}m"))
                    console.print(make_table("📋 PENDING APPROVALS",
                        [("KEY","bright_yellow"),("NUMBER","bright_cyan"),("NAME","bright_green"),("AGE","dim")], rows))
                console.input("\n[dim]PRESS ENTER TO CONTINUE...[/dim]")

            elif choice == "2":
                if not data["pending"]:
                    console.print("[bold yellow]📭 NO PENDING.[/bold yellow]"); time.sleep(1); continue
                rows = [(v["key"], f"+{v['number']}", v.get("name","?")[:20]) for v in data["pending"].values()]
                console.print(make_table("✅ APPROVE WHICH?",
                    [("KEY","bright_yellow"),("NUMBER","bright_cyan"),("NAME","bright_green")], rows))
                sel = stylish_input("ENTER KEY TO APPROVE", color="bright_green")
                if sel in data["pending"]:
                    req = data["pending"].pop(sel)
                    data["approved"][req["number"]] = {
                        "key": sel, "number": req["number"], "name": req.get("name",""),
                        "jid": req.get("jid",""), "approved_at": time.time()
                    }
                    data["revoked"].pop(req["number"], None)
                    save_admin_data(data)
                    ok = await admin_send_reply(client, req["jid"] or f"{req['number']}@s.whatsapp.net",
                                                f"APPROVED {sel}")
                    if ok:
                        console.print(f"[bold bright_green]✅ APPROVED +{req['number']} — KEY: {sel}[/bold bright_green]")
                    else:
                        console.print(f"[bold yellow]⚠ APPROVED LOCALLY BUT REPLY FAILED[/bold yellow]")
                else:
                    console.print("[bold red]❌ KEY NOT FOUND IN PENDING.[/bold red]")
                time.sleep(1.5)

            elif choice == "3":
                if not data["pending"]:
                    console.print("[bold yellow]📭 NO PENDING.[/bold yellow]"); time.sleep(1); continue
                rows = [(v["key"], f"+{v['number']}", v.get("name","?")[:20]) for v in data["pending"].values()]
                console.print(make_table("❌ REJECT WHICH?",
                    [("KEY","bright_yellow"),("NUMBER","bright_cyan"),("NAME","bright_green")], rows))
                sel = stylish_input("ENTER KEY TO REJECT", color="bright_green")
                if sel in data["pending"]:
                    req = data["pending"].pop(sel)
                    data["revoked"][req["number"]] = {
                        "key": sel, "revoked_at": time.time()
                    }
                    save_admin_data(data)
                    await admin_send_reply(client, req["jid"] or f"{req['number']}@s.whatsapp.net",
                                           f"REJECTED {sel}")
                    console.print(f"[bold bright_red]❌ REJECTED +{req['number']}[/bold bright_red]")
                else:
                    console.print("[bold red]❌ KEY NOT FOUND.[/bold red]")
                time.sleep(1.5)

            elif choice == "4":
                if not data["approved"]:
                    console.print("[bold yellow]📭 NO APPROVED USERS.[/bold yellow]")
                else:
                    rows = []
                    for num, info in data["approved"].items():
                        age = int((time.time() - info.get("approved_at", 0)) / 60)
                        rows.append((f"+{num}", info.get("name","?")[:20], info.get("key","")[:8] + "...", f"{age}m"))
                    console.print(make_table("📜 APPROVED USERS",
                        [("NUMBER","bright_cyan"),("NAME","bright_green"),("KEY","bright_yellow"),("SINCE","dim")], rows))
                console.input("\n[dim]PRESS ENTER TO CONTINUE...[/dim]")

            elif choice == "5":
                if not data["approved"]:
                    console.print("[bold yellow]📭 NO APPROVED USERS.[/bold yellow]"); time.sleep(1); continue
                rows = [(f"+{num}", info.get("name","?")[:20]) for num, info in data["approved"].items()]
                console.print(make_table("🚫 REVOKE WHICH?",
                    [("NUMBER","bright_cyan"),("NAME","bright_green")], rows))
                sel = stylish_input("ENTER NUMBER TO REVOKE (NO +)", color="bright_green").lstrip("+")
                if sel in data["approved"]:
                    info = data["approved"].pop(sel)
                    data["revoked"][sel] = {"key": info.get("key",""), "revoked_at": time.time()}
                    save_admin_data(data)
                    jid = info.get("jid") or f"{sel}@s.whatsapp.net"
                    await admin_send_reply(client, jid, f"REVOKED {info.get('key','')}")
                    console.print(f"[bold bright_red]🚫 REVOKED +{sel}[/bold bright_red]")
                else:
                    console.print("[bold red]❌ NUMBER NOT FOUND IN APPROVED.[/bold red]")
                time.sleep(1.5)

            elif choice == "q":
                console.print("[bold bright_yellow]👋 ADMIN PANEL CLOSED.[/bold bright_yellow]")
                dline(); break
        except (KeyboardInterrupt, EOFError):
            console.print("\n[bold bright_yellow]👋 ADMIN PANEL CLOSED.[/bold bright_yellow]"); break
        except Exception as e:
            console.print(f"[dim red]⚠ ERROR: {e}[/dim red]"); time.sleep(1)

# ============================================================
# MAIN MENU (unchanged)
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
        "[bold bright_green]1.[/bold bright_green] [bold bright_white]📱 PAIR WHATSAPP[/bold bright_white]\n[dim]PAIR & LOGIN[/dim]",
        "[bold bright_green]2.[/bold bright_green] [bold bright_white]📤 SEND BULK DIRECT[/bold bright_white]\n[dim]TO NUMBER[/dim]",
        "[bold bright_green]3.[/bold bright_green] [bold bright_white]👥 SEND BULK GROUP[/bold bright_white]\n[dim]TO GROUP[/dim]"
    )
    content = Group(
        Align.center(Text("⚡ NADEEM WHATSAPP SENDER v9.9 ⚡", style="bold bright_magenta")),
        Text.from_markup(f"[bright_cyan]STATUS:-[/bright_cyan] [{status_color}]{status_text.upper()}[/{status_color}]"),
        Text(""),
        tbl, Text(""),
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
            console.print("\n[bold bright_yellow]👋 EXITING...[/bold bright_yellow]"); break
        except Exception: continue

        if choice == "1":
            try:
                phone = get_phone(); state.phone = phone
                creds_path = os.path.join("./nadeem_auth", "creds.json")
                if os.path.isfile(creds_path):
                    try:
                        shutil.rmtree("./nadeem_auth", ignore_errors=True)
                        os.makedirs("./nadeem_auth", exist_ok=True)
                    except Exception: pass
                client, groups = await connect_whatsapp(phone_number=phone, mode="pair", state=state)
                if client:
                    state.user_name = extract_user_name(client)
                    clear_screen(); show_logo(fast=True)
                    console.print("[bold bright_green]✅ WHATSAPP CONNECTED[/bold bright_green]")
                    console.print(f"[bold bright_yellow]👤 NAME:[/bold bright_yellow] [bold bright_cyan]{state.user_name}[/bold bright_cyan]")
                    dline(); await asyncio.sleep(1.2)
                else:
                    console.print("[bold bright_red]❌ PAIRING FAILED.[/bold bright_red]")
            except Exception as e:
                console.print(f"[dim red]⚠ ERROR: {e}[/dim red]")

        elif choice == "2":
            try:
                if not await auto_ensure_connected(state): continue
                targets = ask_target_numbers()
                header = ask_header_name()
                payload = load_message_payload()
                speed = ask_speed()
                last = ask_last_name()
                for t in targets:
                    await send_payload_once(state.client, f"{t}@s.whatsapp.net", t, header, payload, last, speed)
            except Exception as e:
                console.print(f"[dim red]⚠ ERROR: {e}[/dim red]")

        elif choice == "3":
            try:
                if not await auto_ensure_connected(state): continue
                console.print("[bold bright_yellow]⏳ FETCHING GROUPS...[/bold bright_yellow]", soft_wrap=True)
                neon_spinner("LOADING GROUPS", 1.0)
                groups = await fetch_groups_smart(state.client, state.live_groups)
                if not groups:
                    console.print("[bold red]❌ NO GROUPS FOUND.[/bold red]"); sline(); continue
                rows = [(str(i), g["name"][:24], g["id"][:28]) for i, g in enumerate(groups, 1)]
                tl = capture_and_print(make_table("YOUR GROUPS",
                    [("#","dim"),("NAME","bright_cyan"),("UID","bright_green")], rows))
                tl += capture_and_print(f"[dim bright_cyan]{LINE}[/dim bright_cyan]")
                selected = None
                while not selected:
                    sel = stylish_input("SELECT GROUP # OR UID (OR 'Q')", color="bright_green")
                    clear_last_lines(tl + 1)
                    if sel.lower() == "q": break
                    if sel.isdigit():
                        idx = int(sel)
                        if 1 <= idx <= len(groups): selected = groups[idx - 1]; break
                    for g in groups:
                        if sel == g["id"] or sel in g["id"]: selected = g; break
                    if not selected:
                        console.print("[bold red]❌ INVALID.[/bold red]")
                        tl = capture_and_print(make_table("YOUR GROUPS",
                            [("#","dim"),("NAME","bright_cyan"),("UID","bright_green")], rows))
                        tl += capture_and_print(f"[dim bright_cyan]{LINE}[/dim bright_cyan]")
                if not selected: continue
                console.print(f"[bold bright_green]✅ GROUP: {str(selected['name']).upper()}[/bold bright_green]")
                sline()
                mt, mtar = ask_mention_target()
                header = ask_header_name()
                payload = load_message_payload()
                speed = ask_speed()
                last = ask_last_name()
                await send_payload_once(state.client, selected["id"], selected["name"],
                                       header, payload, last, speed,
                                       mention_target=mtar, mention_type=mt,
                                       group_participants=selected.get("participants"))
            except Exception as e:
                console.print(f"[dim red]⚠ ERROR: {e}[/dim red]")

        elif choice == "q":
            console.print("[bold bright_yellow]👋 GOODBYE NADEEM![/bold bright_yellow]"); dline(); break
        else:
            console.print("[bold bright_red]❌ INVALID OPTION.[/bold bright_red]"); sline()

# ============================================================
# MAIN
# ============================================================
async def main():
    state = AppState()
    show_stylish_splash()
    loading_bar("INITIALIZING NADEEM ULTRA SYSTEM", 0.7)
    clear_screen(); show_logo(fast=True)

    # Step 1: Connect or pair
    creds_exist = os.path.isfile("./nadeem_auth/creds.json")
    if not creds_exist:
        console.print("[bold bright_yellow]⚠ NO SAVED WHATSAPP SESSION[/bold bright_yellow]")
        console.print("[bold bright_cyan]📱 PAIRING NEEDED TO CHECK APPROVAL[/bold bright_cyan]")
        sline()
        phone = get_phone()
        state.phone = phone
        client, groups = await connect_whatsapp(phone_number=phone, mode="pair", state=state)
        if not client:
            console.print("[bold bright_red]❌ PAIRING FAILED. EXITING.[/bold bright_red]")
            return
        clear_screen(); show_logo(fast=True)
        console.print("[bold bright_green]✅ WHATSAPP PAIRED[/bold bright_green]")
        console.print(f"[bold bright_yellow]👤 NAME:[/bold bright_yellow] [bold bright_cyan]{state.user_name}[/bold bright_cyan]")
        console.print(f"[bold bright_yellow]📱 NUMBER:[/bold bright_yellow] [bold bright_cyan]+{state.self_number}[/bold bright_cyan]")
        dline()
        await asyncio.sleep(1.2)
    else:
        if not await auto_ensure_connected(state):
            console.print("[bold bright_red]❌ AUTO-CONNECT FAILED.[/bold bright_red]")
            return

    # Step 2: Role detection
    if state.is_admin:
        console.print("[bold bright_green]👑 ADMIN DETECTED — OPENING ADMIN PANEL[/bold bright_green]")
        dline()
        await asyncio.sleep(1.2)
        await admin_panel(state.client)
        return

    # Step 3: User approval check
    console.print("[bold bright_yellow]🔐 CHECKING APPROVAL STATUS...[/bold bright_yellow]")
    sline()
    result = await user_check_or_request_approval(state.client, state.self_number, state.user_name)

    if result == "approved":
        clear_screen(); show_logo(fast=True)
        console.print("[bold bright_green]✅ APPROVED — WELCOME TO NADEEM TOOL[/bold bright_green]")
        console.print(f"[bold bright_yellow]👤 USER:[/bold bright_yellow] [bold bright_cyan]{state.user_name}[/bold bright_cyan]")
        dline()
        await asyncio.sleep(1.5)
        await main_menu(state)
    elif result == "revoked":
        console.print("[bold bright_red]❌ YOUR APPROVAL WAS REVOKED BY ADMIN.[/bold bright_red]")
        console.print("[dim bright_cyan]CONTACT ADMIN OR RE-RUN TO REQUEST AGAIN.[/dim bright_cyan]")
    elif result == "rejected":
        console.print("[bold bright_red]❌ ADMIN REJECTED YOUR REQUEST.[/bold bright_red]")
        console.print("[dim bright_cyan]CONTACT ADMIN FOR MORE INFO.[/dim bright_cyan]")
    elif result == "timeout":
        console.print("[bold bright_red]❌ APPROVAL TIMED OUT (10 MIN).[/bold bright_red]")
        console.print("[dim bright_cyan]RE-RUN TO TRY AGAIN.[/dim bright_cyan]")
    else:
        console.print(f"[bold bright_red]❌ APPROVAL ERROR: {result}[/bold bright_red]")
    dline()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        console.print("\n[bold bright_red]⏹ STOPPED BY BROKEN NADEEM.[/bold bright_red]")
    except Exception as e:
        console.print(f"[bold bright_red]❌ FATAL: {e}[/bold bright_red]")
