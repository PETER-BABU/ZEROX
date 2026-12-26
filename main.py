#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NADEEM WHATSAPP PAIRING & BULK SENDER — ULTIMATE EDITION v10.0
UPDATES:
  ✅ 15-DIGIT APPROVAL KEY SYSTEM
  ✅ AUTO-SEND KEY TO ADMIN (917209101285)
  ✅ ADMIN PANEL IN TERMUX (APPROVE / REMOVE / VIEW)
  ✅ DEVICE APPROVAL PERSISTENCE
  ✅ REVOCATION SUPPORT (when admin online)
  ✅ REAL @ALL MENTION
  ✅ AUTO CLEAN SPACES & SYMBOLS
"""

import subprocess, sys, os, time, asyncio, mimetypes, shutil, random, uuid, inspect, re, json

# ============================================================
# 1. ADMIN + APPROVAL CONFIG
# ============================================================
ADMIN_NUMBER_RAW = "7209101285"
ADMIN_NUMBER_FULL = "917209101285"   # with India country code
ADMIN_JID = f"{ADMIN_NUMBER_FULL}@s.whatsapp.net"

APPROVAL_FILE = "./nadeem_approval.json"
ADMIN_PENDING_FILE = "./admin_pending.json"
ADMIN_APPROVED_FILE = "./admin_approved.json"

DEFAULT_COUNTRY_CODE = "91"

def is_admin_number(phone):
    """Flexible admin number match"""
    if not phone:
        return False
    clean = ''.join(c for c in str(phone) if c.isdigit())
    if not clean:
        return False
    return clean.endswith(ADMIN_NUMBER_RAW) or clean == ADMIN_NUMBER_RAW

def generate_approval_key():
    """Generate 15-char alphanumeric key (strong)"""
    chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    return ''.join(random.choices(chars, k=15))

def format_key_display(key):
    """Format as XXX-XXX-XXX-XXX-XXX"""
    k = str(key).replace("-", "").replace(" ", "").upper()
    return '-'.join(k[i:i+3] for i in range(0, min(len(k), 15), 3))

def _load_json(path, default=None):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {} if default is None else default

def _save_json(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except Exception:
        pass

def load_local_approval():
    return _load_json(APPROVAL_FILE, {})

def save_local_approval(key, phone):
    _save_json(APPROVAL_FILE, {
        "key": str(key).upper(),
        "phone": str(phone),
        "approved_at": time.time(),
        "device": uuid.uuid4().hex[:8].upper()
    })

def is_locally_approved():
    data = load_local_approval()
    return bool(data.get("key"))

def get_my_phone_from_creds():
    try:
        data = _load_json("./nadeem_auth/creds.json", {})
        me = data.get("me", {})
        if isinstance(me, dict):
            jid = me.get("id", "") or me.get("jid", "")
            if jid:
                num = str(jid).split("@")[0].split(":")[0]
                return "".join(c for c in num if c.isdigit())
    except Exception:
        pass
    return ""

def is_admin_device(state):
    """Is this device paired with admin number?"""
    if state and state.phone and is_admin_number(state.phone):
        return True
    creds_phone = get_my_phone_from_creds()
    if creds_phone and is_admin_number(creds_phone):
        return True
    return False

# ============================================================
# 2. AUTO-INSTALL
# ============================================================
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
# 3. IMPORTS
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
# 4. MESSAGE EXTRACTION HELPERS (for approval)
# ============================================================
def extract_incoming_messages(event_data):
    messages = []
    try:
        if isinstance(event_data, dict):
            if "messages" in event_data:
                msgs = event_data["messages"]
                messages = msgs if isinstance(msgs, list) else [msgs]
            elif "key" in event_data or "message" in event_data:
                messages = [event_data]
        elif isinstance(event_data, list):
            messages = event_data
        else:
            if hasattr(event_data, "messages"):
                msgs = getattr(event_data, "messages")
                messages = msgs if isinstance(msgs, list) else [msgs]
            else:
                messages = [event_data]
    except Exception:
        pass
    return messages

def extract_message_text(msg):
    try:
        if isinstance(msg, dict):
            m = msg.get("message", msg)
            if isinstance(m, dict):
                for k in ("conversation", "text", "body"):
                    if k in m and m[k]:
                        return str(m[k])
                ext = m.get("extendedTextMessage")
                if isinstance(ext, dict) and ext.get("text"):
                    return str(ext["text"])
                for media in ("imageMessage", "videoMessage", "documentMessage"):
                    md = m.get(media)
                    if isinstance(md, dict) and md.get("caption"):
                        return str(md["caption"])
            return ""
        else:
            for attr in ("conversation", "text", "body"):
                if hasattr(msg, attr):
                    v = getattr(msg, attr)
                    if v:
                        return str(v)
            m = getattr(msg, "message", None)
            if m:
                return extract_message_text({"message": m})
        return ""
    except Exception:
        return ""

def extract_sender_jid(msg):
    try:
        if isinstance(msg, dict):
            key = msg.get("key", {})
            if isinstance(key, dict):
                if key.get("fromMe"):
                    return ""
                rj = key.get("remoteJid") or key.get("participant") or ""
                return str(rj) if rj else ""
            for k in ("from", "sender", "author"):
                if msg.get(k):
                    return str(msg[k])
        else:
            key = getattr(msg, "key", None)
            if key:
                if getattr(key, "fromMe", False):
                    return ""
                rj = getattr(key, "remoteJid", None) or getattr(key, "participant", None)
                if rj:
                    return str(rj)
            for attr in ("from", "sender", "author"):
                v = getattr(msg, attr, None)
                if v:
                    return str(v)
        return ""
    except Exception:
        return ""

# ============================================================
# 5. STYLISH INPUT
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
# 6. PHONE FORMATTING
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
# 7. SPLASH SCREEN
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
        console.print(Align.center(Text("🚀 INITIALIZING NADEEM ULTRA ENGINE v10.0 🚀", style="bold bright_cyan")))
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
        console.print(Align.center(Text("✦ ADMIN APPROVAL SYSTEM ENABLED ✦", style="bold bright_yellow")))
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
                f"\r{Fore.LIGHTCYAN_EX}{frames[i % len(frames)]} {Fore.LIGHTYELLOW_EX}LOADING SYSTEM [{bar}] {pct:3d}%{Style.RESET_ALL}"
            )
            sys.stdout.flush()
            time.sleep(0.06)
        sys.stdout.write("\r" + " " * (TERM_W) + "\r")
        sys.stdout.flush()
    except Exception:
        pass

    try:
        console.print(Align.center(Text("✅ SPLASH LOADED — WELCOME TO NADEEM v10.0 ✅", style="bold bright_green")))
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
        console.print(Align.center(Text("✦ POWERED BY NADEEM - v10.0 ✦", style="bold bright_cyan")))
    except Exception:
        pass
    dline()
    print()

# ============================================================
# 8. ANIMATIONS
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

    success = await send_message_raw(
        client, jid, full_text, media_path, media_type, mime,
        mentions=mentions, mention_all=mention_all,
        group_participants=group_participants
    )
    return success

# ============================================================
# 9. INPUT HELPERS
# ============================================================
def get_phone():
    console.print("[bold bright_yellow]📱 ENTER WHATSAPP NUMBER (COUNTRY CODE OPTIONAL)[/bold bright_yellow]")
    console.print("[dim bright_cyan]EXAMPLE: 7209101285 OR 917209101285 | AUTO COUNTRY CODE: +91[/dim bright_cyan]")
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
        console.print("[bold red]❌ INVALID. ENTER AT LEAST ONE VALID NUMBER.[/bold red]")

def ask_mention_target():
    console.print("[bold bright_yellow]👤 MENTION TARGET (OPTIONAL)[/bold bright_yellow]")
    console.print("[dim bright_cyan]USE _ / - , OR SPACE | 'ALL' FOR @ALL | BLANK = NONE[/dim bright_cyan]")
    sline()
    raw = stylish_input("MENTION (BLANK=NONE)", color="bright_cyan")
    if not raw:
        sline()
        return ("none", None)
    if raw.strip().lower() == "all":
        sline()
        return ("all", None)
    nums = parse_multiple_numbers(raw)
    if nums:
        console.print(f"[dim bright_cyan]📞 MENTIONS ({len(nums)}): {' '.join('@' + n for n in nums)}[/dim bright_cyan]")
        sline()
        return ("multi", nums)
    sline()
    return ("none", None)

# ============================================================
# 10. FILE PICKER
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
        if head.startswith(b"\xff\xd8\xff") or head.startswith(b"\x89PNG") or head.startswith(b"GIF8"):
            return "image", ".jpg"
        if head.startswith(b"%PDF"):
            return "document", ".pdf"
        if head.startswith(b"PK\x03\x04"):
            return "document", ext or ".zip"
        if head.startswith(b"OggS"):
            return "audio", ".ogg"
        if head.startswith(b"ID3") or head.startswith(b"\xff\xfb"):
            return "audio", ".mp3"
        if len(head) > 12 and head[4:8] == b"ftyp":
            return "video", ".mp4"
        if head.startswith(b"\x1a\x45\xdf\xa3"):
            return "video", ".mkv"
        if ext in [".jpg", ".jpeg", ".png", ".webp", ".gif"]:
            return "image", ext
        if ext in [".mp4", ".mkv", ".mov", ".3gp"]:
            return "video", ext
        if ext in [".mp3", ".ogg", ".wav", ".m4a", ".opus"]:
            return "audio", ext
        if ext in [".txt", ".text", ".csv"]:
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
                  os.path.expanduser("~")]
    cur = next((c for c in candidates if c and os.path.isdir(c)), os.getcwd())

    while True:
        try:
            lines_printed = capture_and_print(f"[bold bright_cyan]📂 BROWSER: {cur}[/bold bright_cyan]")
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
                lines_printed += capture_and_print("[bold yellow]⚠ EMPTY.[/bold yellow]")
                nxt = stylish_input("PATH (OR 'Q')", color="bright_yellow")
                clear_last_lines(lines_printed + 1)
                if nxt.lower() == "q":
                    return None
                if os.path.isdir(nxt):
                    cur = nxt
                continue

            lines_printed += capture_and_print(make_table("CHOOSE FILE",
                                     [("#", "dim"), ("NAME", "bright_cyan"), ("SIZE", "bright_green")], rows))
            sel = stylish_input("SELECT # (OR 'Q')", color="bright_green")
            clear_last_lines(lines_printed + 2)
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
            return None
        temp_path = os.path.join(os.getcwd(), f"picked_{int(time.time())}.bin")
        proc = subprocess.run(["termux-storage-get", temp_path], timeout=180)
        if proc.returncode == 0 and os.path.isfile(temp_path) and os.path.getsize(temp_path) > 0:
            _, ext = detect_file_type(temp_path)
            new_path = os.path.join(os.getcwd(), f"picked_{int(time.time())}{ext}")
            try:
                os.rename(temp_path, new_path)
            except Exception:
                new_path = temp_path
            return new_path
    except Exception:
        pass
    return None

def pick_file_termux(desc="ENTER MESSAGE FILE"):
    while True:
        try:
            console.print(f"[bold bright_yellow]📂 {str(desc).upper()}[/bold bright_yellow]")
            raw = stylish_input("FILE (ENTER=DEFAULT, P=PICKER, B=BROWSER)", color="bright_green")
            path = None
            if raw == "":
                if os.path.isfile(DEFAULT_EMOJI_FILE):
                    path = DEFAULT_EMOJI_FILE
            elif raw.lower() == "p":
                path = _android_picker()
            elif raw.lower() == "b":
                path = browse_files_in_termux()
            else:
                norm = normalize_android_path(raw)
                if os.path.isfile(norm):
                    path = norm
            if path and os.path.isfile(path):
                ftype, _ = detect_file_type(path)
                console.print(f"[bold bright_green]✅ {ftype.upper()} FILE LOADED[/bold bright_green]")
                sline()
                return path
            console.print("[bold bright_red]❌ FILE NOT FOUND.[/bold bright_red]")
        except Exception:
            continue

def load_message_payload():
    try:
        path = pick_file_termux("ENTER MESSAGE FILE")
        if not path:
            return {'lines': [], 'body': '', 'path': None, 'type': None, 'mime': None, 'filename': None}
        ftype, _ = detect_file_type(path)
        if ftype == "text":
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            lines = [l.strip() for l in content.splitlines() if l.strip()]
            if not lines:
                lines = ["(EMPTY)"]
            console.print(f"[dim bright_cyan]📄 {len(lines)} LINES LOADED[/dim bright_cyan]")
            sline()
            return {'lines': lines, 'body': '', 'path': None, 'type': 'text',
                    'mime': None, 'filename': os.path.basename(path)}
        mime = mimetypes.guess_type(path)[0] or "application/octet-stream"
        return {'lines': [], 'body': '', 'path': path, 'type': ftype,
                'mime': mime, 'filename': os.path.basename(path)}
    except Exception:
        return {'lines': [], 'body': '', 'path': None, 'type': None, 'mime': None, 'filename': None}

# ============================================================
# 11. GROUP + PARTICIPANT HELPERS
# ============================================================
def parse_group_obj(g, fallback_id=None):
    try:
        gid = gname = None
        if isinstance(g, dict):
            gid = g.get("id") or g.get("jid") or g.get("group_id") or fallback_id
            gname = g.get("subject") or g.get("name") or g.get("title") or g.get("notify")
        else:
            gid = getattr(g, "id", None) or getattr(g, "jid", None) or fallback_id
            gname = getattr(g, "subject", None) or getattr(g, "name", None)
        if gid and "@g.us" in str(gid):
            return str(gid), str(gname or gid)
    except Exception:
        pass
    return None, None

def extract_participants_from_group_obj(g):
    participants = []
    try:
        p_list = g.get("participants") if isinstance(g, dict) else getattr(g, "participants", None)
        if p_list:
            for p in p_list:
                jid = p.get("id") if isinstance(p, dict) else getattr(p, "id", None)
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
                        groups[gid] = {"id": gid, "name": gname,
                                       "participants": extract_participants_from_group_obj(obj)}
                else:
                    for k, v in obj.items():
                        gid, gname = parse_group_obj(v, fallback_id=k)
                        if gid:
                            groups[gid] = {"id": gid, "name": gname,
                                           "participants": extract_participants_from_group_obj(v)}
            elif isinstance(obj, (list, tuple, set)):
                for item in obj:
                    add_raw(item)
            else:
                gid, gname = parse_group_obj(obj, fallback_id=fallback_id)
                if gid:
                    groups[gid] = {"id": gid, "name": gname,
                                   "participants": extract_participants_from_group_obj(obj)}

        for attr in ["groups", "chats", "store", "metadata", "contacts", "state"]:
            try:
                val = getattr(client, attr, None)
                if val is not None:
                    add_raw(val)
            except Exception:
                pass
    except Exception:
        pass
    return list(groups.values())

async def fetch_group_participants(client, group_jid):
    for method_name in ("group_metadata", "fetch_group_metadata", "get_group_metadata",
                        "get_group_info", "fetch_group_info"):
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
    return []

# ============================================================
# 12. USER NAME EXTRACTOR
# ============================================================
def extract_user_name(client):
    candidates = []
    try:
        data = _load_json("./nadeem_auth/creds.json", {})
        me = data.get("me", {})
        if isinstance(me, dict):
            for k in ("name", "notify", "verifiedName", "pushName", "id"):
                if me.get(k):
                    candidates.append(str(me[k]))
    except Exception:
        pass
    for c in candidates:
        c = c.strip()
        if not c:
            continue
        if "@" in c:
            num = c.split("@")[0].split(":")[0]
            if num.isdigit():
                return num
        if not c.isdigit() and len(c) > 1:
            return c.upper()
    for c in candidates:
        if c.isdigit() and len(c) >= 10:
            return c
    return "WHATSAPP USER"

# ============================================================
# 13. APP STATE
# ============================================================
class AppState:
    def __init__(self):
        self.client = None
        self.live_groups = {}
        self.phone = None
        self.user_name = "NOT CONNECTED"
        self.connected = False
        self.already_paired = os.path.isfile("./nadeem_auth/creds.json")

# ============================================================
# 14. WHATSAPP CONNECT
# ============================================================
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
            if not items:
                return
            if isinstance(items, dict):
                items = list(items.values())
            for g in items:
                gid, gname = parse_group_obj(g)
                if gid:
                    live_groups[gid] = {"id": gid, "name": gname,
                                        "participants": extract_participants_from_group_obj(g)}
        except Exception:
            pass

    for ev_name in ["groups.upsert", "groups.update", "chats.set", "messaging-history.set"]:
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
                    code_sent = False
            except Exception as e:
                console.print(f"[bold red]❌ PAIRING FAILED: {e}[/bold red]")
                code_sent = False

    async def on_update(update):
        try:
            conn = update.get("connection") if isinstance(update, dict) else getattr(update, "connection", None)
            qr = update.get("qr") if isinstance(update, dict) else getattr(update, "qr", None)
            if conn and str(conn).lower() == "open":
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
    user_name = extract_user_name(client)
    if state:
        state.user_name = user_name
        state.connected = True
        state.client = client
        state.live_groups.update(live_groups)
    return client, live_groups

# ============================================================
# 15. APPROVAL REQUEST FLOW (USER SIDE)
# ============================================================
async def do_approval_request(state):
    """Generate key, send to admin, wait for approval"""
    key = generate_approval_key()
    key_display = format_key_display(key)

    clear_screen()
    show_logo()
    console.print("[bold bright_yellow]🔐 APPROVAL REQUIRED 🔐[/bold bright_yellow]")
    dline()
    console.print(f"[bold bright_cyan]YOUR 15-CHAR KEY:[/bold bright_cyan]")
    console.print(Align.center(Text(key_display, style="bold bright_green")))
    dline()
    console.print(f"[bright_cyan]📤 Sending to admin:[/bright_cyan] [bold yellow]+{ADMIN_NUMBER_FULL}[/bold yellow]")

    # Send key to admin
    msg_text = (
        f"🔑 KEY_REQUEST\n"
        f"KEY:{key}\n"
        f"FROM:+{state.phone or 'UNKNOWN'}\n"
        f"TIME:{time.strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"DEVICE:TERMUX"
    )

    sent_ok = False
    try:
        await state.client.send_message(ADMIN_JID, {"text": msg_text})
        sent_ok = True
        console.print("[bold bright_green]✅ Key sent to admin[/bold bright_green]")
    except Exception as e:
        console.print(f"[bold red]⚠ Auto-send failed: {e}[/bold red]")
        console.print(f"[bold yellow]📱 Manually send this to +{ADMIN_NUMBER_FULL}:[/bold yellow]")
        console.print(Align.center(Text(f"KEY:{key}", style="bold bright_green on black")))

    dline()
    console.print("[bold bright_yellow]⏳ WAITING FOR ADMIN APPROVAL...[/bold bright_yellow]")
    console.print("[dim]Tool will auto-start when approved. Ctrl+C to cancel.[/dim]")
    dline()

    approval_event = asyncio.Event()
    key_upper = key.upper()

    async def on_approval_msg(data):
        try:
            for msg in extract_incoming_messages(data):
                text = extract_message_text(msg)
                sender = extract_sender_jid(msg)
                if not text:
                    continue
                if not is_admin_number(sender):
                    continue
                upper = text.upper().replace("-", "").replace(" ", "")
                if "APPROVED" in upper and key_upper in upper:
                    approval_event.set()
                    return
        except Exception:
            pass

    try:
        state.client.on("messages.upsert", on_approval_msg)
    except Exception:
        pass

    try:
        await asyncio.wait_for(approval_event.wait(), timeout=3600)
    except asyncio.TimeoutError:
        console.print("[bold red]❌ TIMEOUT — Approval not received in 1 hour.[/bold red]")
        return False

    save_local_approval(key, state.phone or "")
    clear_screen()
    show_logo()
    console.print("[bold bright_green]✅✅✅ APPROVED! WELCOME TO NADEEM v10.0 ✅✅✅[/bold bright_green]")
    console.print(f"[bright_cyan]KEY:[/bright_cyan] [bold bright_green]{key_display}[/bold bright_green]")
    dline()
    await asyncio.sleep(2.5)
    return True

# ============================================================
# 16. VERIFY APPROVAL (revocation check)
# ============================================================
async def verify_approval_online(state):
    """Check with admin if approval still valid"""
    data = load_local_approval()
    key = str(data.get("key", "")).upper()
    if not key:
        return False
    if not state.client:
        return True

    try:
        await state.client.send_message(ADMIN_JID, {"text": f"VERIFY:{key}"})
    except Exception:
        return True  # Can't verify, assume valid

    verify_event = asyncio.Event()
    is_valid = [True]

    async def on_verify_response(data):
        try:
            for msg in extract_incoming_messages(data):
                text = extract_message_text(msg)
                sender = extract_sender_jid(msg)
                if not is_admin_number(sender):
                    continue
                upper = text.upper().replace("-", "").replace(" ", "")
                if f"REVOKED:{key}" in upper or f"REVOKED{key}" in upper:
                    is_valid[0] = False
                    verify_event.set()
                elif f"VALID:{key}" in upper or f"VALID{key}" in upper:
                    is_valid[0] = True
                    verify_event.set()
        except Exception:
            pass

    try:
        state.client.on("messages.upsert", on_verify_response)
    except Exception:
        pass

    try:
        await asyncio.wait_for(verify_event.wait(), timeout=12)
    except asyncio.TimeoutError:
        pass

    return is_valid[0]

# ============================================================
# 17. ADMIN PANEL
# ============================================================
async def admin_panel(state):
    """Admin panel — approve/remove/view keys"""
    if not state.client:
        console.print("[bold red]❌ Admin panel needs WhatsApp connection.[/bold red]")
        return

    if not is_admin_device(state):
        console.print(f"[bold red]❌ ACCESS DENIED — Admin number only (+{ADMIN_NUMBER_FULL})[/bold red]")
        sline()
        await asyncio.sleep(2)
        return

    pending_file = ADMIN_PENDING_FILE
    approved_file = ADMIN_APPROVED_FILE

    def load(file, default=None):
        return _load_json(file, default if default is not None else {})

    def save(file, data):
        _save_json(file, data)

    # Message listener for incoming key requests / verify requests
    async def on_admin_msg(data):
        try:
            for msg in extract_incoming_messages(data):
                text = extract_message_text(msg)
                sender = extract_sender_jid(msg)
                if not text or not sender:
                    continue
                upper = text.upper()

                # Key request
                if "KEY:" in upper:
                    match = re.search(r'KEY:?\s*([A-Z0-9\-]{10,})', upper)
                    if match:
                        key = match.group(1).replace("-", "").replace(" ", "")
                        if len(key) >= 10:
                            pending = load(pending_file, {})
                            if key not in pending:
                                pending[key] = {
                                    "sender": sender,
                                    "received_at": time.time(),
                                    "raw": text[:200]
                                }
                                save(pending_file, pending)
                                console.print(f"\n[bold yellow]📥 NEW KEY REQUEST:[/bold yellow] [bright_green]{format_key_display(key)}[/bright_green] [dim]from {sender}[/dim]")

                # Verify request
                if "VERIFY:" in upper:
                    match = re.search(r'VERIFY:?\s*([A-Z0-9]{10,})', upper)
                    if match:
                        key = match.group(1).replace("-", "").replace(" ", "")
                        approved = load(approved_file, {})
                        try:
                            if key in approved:
                                await state.client.send_message(sender, {"text": f"VALID:{key}"})
                            else:
                                await state.client.send_message(sender, {"text": f"REVOKED:{key}"})
                        except Exception:
                            pass
        except Exception:
            pass

    try:
        state.client.on("messages.upsert", on_admin_msg)
    except Exception:
        pass

    console.print("[bold bright_magenta]👑 ADMIN PANEL ACTIVATED — LISTENING FOR REQUESTS[/bold bright_magenta]")
    await asyncio.sleep(1)

    while True:
        try:
            clear_screen()
            show_logo()
            pending = load(pending_file, {})
            approved = load(approved_file, {})

            console.print("[bold bright_magenta]👑 NADEEM ADMIN PANEL 👑[/bold bright_magenta]")
            dline()
            console.print(f"[bright_cyan]📥 PENDING:[/bright_cyan] [bold yellow]{len(pending)}[/bold yellow] | "
                          f"[bright_cyan]✅ APPROVED:[/bright_cyan] [bold bright_green]{len(approved)}[/bold bright_green]")
            sline()
            console.print("[bold bright_white]1.[/bold bright_white] [cyan]View Pending Requests[/cyan]")
            console.print("[bold bright_white]2.[/bold bright_white] [green]View Approved Keys[/green]")
            console.print("[bold bright_white]3.[/bold bright_white] [yellow]Approve a Key[/yellow]")
            console.print("[bold bright_white]4.[/bold bright_white] [red]Remove Approval[/red]")
            console.print("[bold bright_white]5.[/bold bright_white] [magenta]Back to Main Menu[/magenta]")
            sline()

            choice = stylish_input("SELECT (1-5)", color="bright_green").lower()

            if choice == "1":
                clear_screen()
                console.print("[bold bright_yellow]📥 PENDING REQUESTS[/bold bright_yellow]")
                dline()
                if not pending:
                    console.print("[bold yellow]No pending requests.[/bold yellow]")
                else:
                    for key, info in pending.items():
                        console.print(f"[bold bright_cyan]KEY:[/bold bright_cyan] [bold bright_green]{format_key_display(key)}[/bold bright_green]")
                        console.print(f"[dim]  Sender: {info.get('sender', 'N/A')}[/dim]")
                        console.print(f"[dim]  Time:   {time.ctime(info.get('received_at', 0))}[/dim]")
                        sline()
                try:
                    input("\nPress Enter to continue...")
                except Exception:
                    pass

            elif choice == "2":
                clear_screen()
                console.print("[bold bright_green]✅ APPROVED KEYS[/bold bright_green]")
                dline()
                if not approved:
                    console.print("[bold yellow]No approved keys.[/bold yellow]")
                else:
                    for key, info in approved.items():
                        console.print(f"[bold bright_cyan]KEY:[/bold bright_cyan] [bold bright_green]{format_key_display(key)}[/bold bright_green]")
                        console.print(f"[dim]  Phone:     {info.get('phone', 'N/A')}[/dim]")
                        console.print(f"[dim]  Approved:  {time.ctime(info.get('approved_at', 0))}[/dim]")
                        sline()
                try:
                    input("\nPress Enter to continue...")
                except Exception:
                    pass

            elif choice == "3":
                clear_screen()
                console.print("[bold bright_yellow]✅ APPROVE A KEY[/bold bright_yellow]")
                console.print(f"[dim]Pending keys: {len(pending)}[/dim]")
                dline()
                if not pending:
                    console.print("[bold yellow]No pending requests to approve.[/bold yellow]")
                    try:
                        input("\nPress Enter...")
                    except Exception:
                        pass
                    continue

                # Show pending list
                keys_list = list(pending.keys())
                for i, k in enumerate(keys_list, 1):
                    console.print(f"  {i}. {format_key_display(k)}  [dim]from {pending[k].get('sender','?')}[/dim]")
                sline()
                raw_in = stylish_input("KEY TO APPROVE (OR #NUMBER)", color="bright_green").strip()
                if not raw_in:
                    continue

                # Resolve key
                chosen_key = None
                if raw_in.isdigit() and 1 <= int(raw_in) <= len(keys_list):
                    chosen_key = keys_list[int(raw_in) - 1]
                else:
                    candidate = raw_in.upper().replace("-", "").replace(" ", "")
                    if candidate in pending:
                        chosen_key = candidate

                if not chosen_key:
                    console.print("[bold red]❌ Key not found in pending.[/bold red]")
                    try:
                        input("Press Enter...")
                    except Exception:
                        pass
                    continue

                # Approve
                approved[chosen_key] = {
                    "phone": pending[chosen_key].get("sender", ""),
                    "approved_at": time.time()
                }
                save(approved_file, approved)

                # Notify user
                sender = pending[chosen_key].get("sender")
                if sender:
                    try:
                        await state.client.send_message(sender, {
                            "text": f"✅ APPROVED\nKEY:{chosen_key}\nTime:{time.strftime('%Y-%m-%d %H:%M:%S')}"
                        })
                        console.print(f"[bold bright_green]✅ User notified: {sender}[/bold bright_green]")
                    except Exception as e:
                        console.print(f"[bold yellow]⚠ Could not notify: {e}[/bold yellow]")

                # Remove from pending
                del pending[chosen_key]
                save(pending_file, pending)
                console.print(f"[bold bright_green]✅ APPROVED: {format_key_display(chosen_key)}[/bold bright_green]")
                try:
                    input("\nPress Enter...")
                except Exception:
                    pass

            elif choice == "4":
                clear_screen()
                console.print("[bold bright_red]🗑 REMOVE APPROVAL[/bold bright_red]")
                dline()
                if not approved:
                    console.print("[bold yellow]No approved keys to remove.[/bold yellow]")
                    try:
                        input("\nPress Enter...")
                    except Exception:
                        pass
                    continue

                keys_list = list(approved.keys())
                for i, k in enumerate(keys_list, 1):
                    console.print(f"  {i}. {format_key_display(k)}  [dim]{approved[k].get('phone','?')}[/dim]")
                sline()
                raw_in = stylish_input("KEY TO REMOVE (OR #NUMBER)", color="bright_green").strip()
                if not raw_in:
                    continue

                chosen_key = None
                if raw_in.isdigit() and 1 <= int(raw_in) <= len(keys_list):
                    chosen_key = keys_list[int(raw_in) - 1]
                else:
                    candidate = raw_in.upper().replace("-", "").replace(" ", "")
                    if candidate in approved:
                        chosen_key = candidate

                if not chosen_key:
                    console.print("[bold red]❌ Key not found.[/bold red]")
                    try:
                        input("Press Enter...")
                    except Exception:
                        pass
                    continue

                # Notify user of revocation (if we have sender)
                try:
                    user_jid = approved[chosen_key].get("phone")
                    if user_jid and "@" not in user_jid:
                        user_jid = f"{user_jid}@s.whatsapp.net"
                    if user_jid:
                        await state.client.send_message(user_jid, {
                            "text": f"❌ REVOKED:{chosen_key}\nYour approval has been removed."
                        })
                        console.print(f"[bold yellow]📤 Revocation sent to {user_jid}[/bold yellow]")
                except Exception:
                    pass

                del approved[chosen_key]
                save(approved_file, approved)
                console.print(f"[bold bright_green]✅ REMOVED: {format_key_display(chosen_key)}[/bold bright_green]")
                try:
                    input("\nPress Enter...")
                except Exception:
                    pass

            elif choice == "5":
                break

        except KeyboardInterrupt:
            break
        except Exception as e:
            console.print(f"[dim red]⚠ Admin panel error: {e}[/dim red]")
            await asyncio.sleep(1)

# ============================================================
# 18. CORE SEND LOGIC
# ============================================================
def build_caption(header, body, last):
    parts = [p for p in (header, body, last) if p and str(p).strip()]
    return " ".join(parts)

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
                    pass
    except Exception:
        pass

async def invoke_send_any(client, jid, payload):
    for name in ("send_message", "sendMessage"):
        fn = getattr(client, name, None)
        if callable(fn):
            for args in [(jid, payload), (jid=jid, message=payload), (jid=jid, content=payload)]:
                try:
                    res = fn(*args) if isinstance(args, tuple) else fn(**args)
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

    await force_assert_sessions(client, jid)
    await asyncio.sleep(0.25)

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
        if mention_all:
            payload["mention_all"] = True
        if mentions:
            payload["mentions"] = mentions
        return await invoke_send_any(client, jid, payload)

    payload = {"text": full_text}
    if mention_all:
        payload["mention_all"] = True
    if mentions:
        payload["mentions"] = mentions
    return await invoke_send_any(client, jid, payload)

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
                except Exception:
                    success = False

                if not success:
                    failed += 1
                    console.print(f"[bold bright_red]❌ FAILED #{count}[/bold bright_red]")
                sline()

                if speed > 0:
                    try:
                        await asyncio.sleep(speed)
                    except asyncio.CancelledError:
                        raise
        except (KeyboardInterrupt, asyncio.CancelledError):
            print()
            dline()
            console.print(make_panel(
                f"[bold bright_yellow]⏹ STOPPED[/bold bright_yellow]\n"
                f"[bright_cyan]SENT:[/bright_cyan] [bold bright_green]{count - failed}[/bold bright_green] | "
                f"[bright_cyan]FAILED:[/bright_cyan] [bold bright_red]{failed}[/bold bright_red] | "
                f"[bright_cyan]TOTAL:[/bright_cyan] [bold bright_white]{count}[/bold bright_white]",
                border_style="bright_yellow", title="SUMMARY"))
            dline()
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

async def fetch_groups_smart(client, live_groups):
    groups = dict(live_groups)
    try:
        for attr in dir(client):
            low = attr.lower()
            if "group" in low and any(k in low for k in ("fetch", "get", "all", "list")):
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
                                        groups[gid] = {"id": gid, "name": gname,
                                                       "participants": extract_participants_from_group_obj(v)}
                            elif isinstance(res, list):
                                for v in res:
                                    gid, gname = parse_group_obj(v)
                                    if gid:
                                        groups[gid] = {"id": gid, "name": gname,
                                                       "participants": extract_participants_from_group_obj(v)}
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
# 19. MAIN MENU
# ============================================================
def build_main_menu_renderable(state):
    status_color = "bright_green" if state.connected else "bright_red"
    status_text = f"CONNECTED ➤ {state.user_name}" if state.connected else "NOT CONNECTED"

    admin_flag = is_admin_device(state)
    approval_flag = is_locally_approved()

    tbl = Table(box=box.SQUARE, show_header=False, show_edge=True,
                border_style="bright_cyan", expand=True, padding=(0, 1))
    tbl.add_column(justify="center", ratio=1)
    tbl.add_column(justify="center", ratio=1)
    tbl.add_column(justify="center", ratio=1)

    tbl.add_row(
        "[bold bright_green]1.[/bold bright_green] [bold bright_white]📱 PAIR & LOGIN[/bold bright_white]\n[dim]PAIR WHATSAPP[/dim]",
        "[bold bright_green]2.[/bold bright_green] [bold bright_white]📤 BULK DIRECT[/bold bright_white]\n[dim]SEND TO NUMBER[/dim]",
        "[bold bright_green]3.[/bold bright_green] [bold bright_white]👥 BULK GROUP[/bold bright_white]\n[dim]SEND TO GROUP[/dim]"
    )

    if admin_flag:
        tbl.add_row(
            "[bold bright_magenta]4.[/bold bright_magenta] [bold bright_white]👑 ADMIN PANEL[/bold bright_white]\n[dim]APPROVE / REMOVE[/dim]",
            "", ""
        )

    approval_status = "✅ ADMIN" if admin_flag else ("✅ APPROVED" if approval_flag else "❌ NOT APPROVED")
    approval_color = "bright_magenta" if admin_flag else ("bright_green" if approval_flag else "bright_red")

    content = Group(
        Align.center(Text("⚡ NADEEM WHATSAPP SENDER v10.0 ⚡", style="bold bright_magenta")),
        Text.from_markup(f"[bright_cyan]STATUS:-[/bright_cyan] [{status_color}]{status_text.upper()}[/{status_color}]"),
        Text.from_markup(f"[bright_cyan]APPROVAL:-[/bright_cyan] [{approval_color}]{approval_status}[/{approval_color}]"),
        Text(""),
        tbl,
        Text(""),
        Align.center(Text("💡 TYPE 'Q' OR CTRL+C TO EXIT", style="bold bright_yellow"))
    )

    return Panel(content,
                 title="[bold bright_yellow]⚡ MAIN MENU ⚡[/bold bright_yellow]",
                 border_style="bright_magenta",
                 padding=(0, 1),
                 width=BOX_WIDTH, expand=False)

async def main_menu(state):
    while True:
        try:
            dline()
            menu_lines = capture_and_print(build_main_menu_renderable(state))
            sline()
            choice = stylish_input("SELECT OPTION", color="bright_green").lower()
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
                creds_path = os.path.join("./nadeem_auth", "creds.json")
                if os.path.isfile(creds_path):
                    try:
                        shutil.rmtree("./nadeem_auth", ignore_errors=True)
                        os.makedirs("./nadeem_auth", exist_ok=True)
                    except Exception:
                        pass

                client, groups = await connect_whatsapp(phone_number=phone, mode="pair", state=state)
                if client:
                    state.user_name = extract_user_name(client)
                    clear_screen()
                    show_logo(fast=True)
                    console.print("[bold bright_green]✅ CONNECTED SUCCESSFULLY[/bold bright_green]")
                    console.print(f"[bold bright_yellow]👤 NAME:[/bold bright_yellow] [bold bright_cyan]{state.user_name}[/bold bright_cyan]")

                    # Admin check
                    if is_admin_device(state):
                        console.print("[bold bright_magenta]👑 ADMIN ACCESS GRANTED[/bold bright_magenta]")
                    elif not is_locally_approved():
                        console.print("[bold bright_yellow]🔐 Approval required — redirecting...[/bold bright_yellow]")
                        dline()
                        await asyncio.sleep(2)
                        if not await do_approval_request(state):
                            console.print("[bold red]❌ Approval failed.[/bold red]")
                            continue
                    else:
                        console.print("[bold bright_green]✅ APPROVED[/bold bright_green]")
                    dline()
                    await asyncio.sleep(1.5)
                    clear_screen()
                    show_logo(fast=True)
                else:
                    console.print("[bold bright_red]❌ PAIRING FAILED.[/bold bright_red]")
                    sline()
            except Exception as e:
                console.print(f"[dim red]⚠ ERROR: {e}[/dim red]")

        elif choice == "2":
            if not state.client:
                console.print("[bold red]❌ Please pair WhatsApp first (option 1).[/bold red]")
                sline()
                continue
            if not is_admin_device(state) and not is_locally_approved():
                console.print("[bold red]❌ Approval required. Pair and request approval first.[/bold red]")
                sline()
                continue
            try:
                targets = ask_target_numbers()
                header = ask_header_name()
                payload = load_message_payload()
                speed = ask_speed()
                last = ask_last_name()
                for t in targets:
                    jid = f"{t}@s.whatsapp.net"
                    await send_payload_once(state.client, jid, t, header, payload, last, speed)
            except Exception as e:
                console.print(f"[dim red]⚠ ERROR: {e}[/dim red]")

        elif choice == "3":
            if not state.client:
                console.print("[bold red]❌ Please pair WhatsApp first (option 1).[/bold red]")
                sline()
                continue
            if not is_admin_device(state) and not is_locally_approved():
                console.print("[bold red]❌ Approval required. Pair and request approval first.[/bold red]")
                sline()
                continue
            try:
                console.print("[bold bright_yellow]⏳ FETCHING GROUPS...[/bold bright_yellow]")
                neon_spinner("LOADING GROUPS", 1.0)
                groups = await fetch_groups_smart(state.client, state.live_groups)
                if not groups:
                    console.print("[bold red]❌ NO GROUPS FOUND.[/bold red]")
                    sline()
                    continue

                rows = [(str(i), g["name"][:24], g["id"][:28]) for i, g in enumerate(groups, 1)]
                table_lines = capture_and_print(make_table(
                    "YOUR GROUPS",
                    [("#", "dim"), ("NAME", "bright_cyan"), ("UID", "bright_green")], rows))
                table_lines += capture_and_print(f"[dim bright_cyan]{LINE}[/dim bright_cyan]")

                selected = None
                while not selected:
                    sel = stylish_input("SELECT # OR UID (OR 'Q')", color="bright_green")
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
                        console.print("[bold bright_red]❌ INVALID. TRY AGAIN.[/bold bright_red]")
                        table_lines = capture_and_print(make_table(
                            "YOUR GROUPS",
                            [("#", "dim"), ("NAME", "bright_cyan"), ("UID", "bright_green")], rows))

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
                console.print(f"[dim red]⚠ ERROR: {e}[/dim red]")

        elif choice == "4":
            if not is_admin_device(state):
                console.print("[bold red]❌ Admin access only.[/bold red]")
                sline()
                continue
            await admin_panel(state)
            clear_screen()
            show_logo(fast=True)

        elif choice == "q":
            console.print("[bold bright_yellow]👋 GOODBYE NADEEM![/bold bright_yellow]")
            dline()
            break

        else:
            console.print("[bold bright_red]❌ INVALID OPTION.[/bold bright_red]")
            sline()

# ============================================================
# 20. PRE-STARTUP APPROVAL GATE
# ============================================================
async def pre_startup_gate(state):
    """Ensure user is paired + approved before main menu"""

    # CASE A: Already paired (creds exist)
    if state.already_paired:
        console.print("[bold bright_yellow]🔄 AUTO-CONNECTING SAVED SESSION...[/bold bright_yellow]")
        client, _ = await connect_whatsapp(phone_number=None, mode="reconnect", state=state)
        if not client:
            console.print("[bold red]⚠ Auto-connect failed. You can re-pair from menu option 1.[/bold red]")
            return True  # Allow menu to show so user can re-pair

        state.user_name = extract_user_name(client)
        clear_screen()
        show_logo(fast=True)
        console.print(f"[bold bright_yellow]👤 NAME:[/bold bright_yellow] [bold bright_cyan]{state.user_name}[/bold bright_cyan]")

        # Admin device — full access
        if is_admin_device(state):
            console.print("[bold bright_magenta]👑 ADMIN ACCESS GRANTED — FULL CONTROL[/bold bright_magenta]")
            dline()
            await asyncio.sleep(2)
            clear_screen()
            show_logo(fast=True)
            return True

        # Locally approved — verify with admin if possible
        if is_locally_approved():
            console.print("[bold bright_green]✅ APPROVED — Verifying with admin...[/bold bright_green]")
            valid = await verify_approval_online(state)
            if not valid:
                console.print("[bold bright_red]❌ Approval revoked by admin![/bold bright_red]")
                try:
                    os.remove(APPROVAL_FILE)
                except Exception:
                    pass
                dline()
                await asyncio.sleep(2)
                # Fall through to approval request
            else:
                console.print("[bold bright_green]✅ Verification passed[/bold bright_green]")
                dline()
                await asyncio.sleep(1.5)
                clear_screen()
                show_logo(fast=True)
                return True

        # Need approval
        console.print("[bold bright_yellow]🔐 APPROVAL REQUIRED[/bold bright_yellow]")
        dline()
        await asyncio.sleep(1.5)
        return await do_approval_request(state)

    # CASE B: First-time setup — must pair
    console.print("[bold bright_yellow]🔐 FIRST-TIME SETUP[/bold bright_yellow]")
    console.print("[bright_cyan]You need to pair WhatsApp first to request approval.[/bright_cyan]")
    dline()
    console.print("[bright_yellow]Press Enter to start pairing...[/bright_yellow]")
    try:
        input()
    except Exception:
        pass

    phone = get_phone()
    state.phone = phone

    client, _ = await connect_whatsapp(phone_number=phone, mode="pair", state=state)
    if not client:
        console.print("[bold red]❌ Pairing failed. Exiting.[/bold red]")
        return False

    state.user_name = extract_user_name(client)

    # Admin check
    if is_admin_device(state):
        console.print("[bold bright_magenta]👑 ADMIN DETECTED — FULL ACCESS[/bold bright_magenta]")
        await asyncio.sleep(2)
        clear_screen()
        show_logo(fast=True)
        return True

    # Request approval
    console.print("[bold bright_yellow]🔐 Requesting approval from admin...[/bold bright_yellow]")
    await asyncio.sleep(1.5)
    return await do_approval_request(state)

# ============================================================
# 21. MAIN
# ============================================================
async def main():
    state = AppState()
    show_stylish_splash()
    loading_bar("INITIALIZING NADEEM ULTRA SYSTEM", 0.7)
    clear_screen()
    show_logo(fast=True)

    try:
        # Approval gate — returns False if user exits or fails
        ready = await pre_startup_gate(state)
        if not ready:
            console.print("[bold bright_red]❌ Startup aborted. Tool requires approval.[/bold bright_red]")
            return

        # Main menu
        await main_menu(state)

    except KeyboardInterrupt:
        console.print("\n[bold bright_red]⏹ STOPPED BY USER[/bold bright_red]")
    except Exception as e:
        console.print(f"[bold bright_red]❌ ERROR: {e}[/bold bright_red]")

if __name__ == "__main__":
    asyncio.run(main())
