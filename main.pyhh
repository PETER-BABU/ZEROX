#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NADEEM WHATSAPP PAIRING & BULK SENDER — v10.0
NEW: 15-digit key + GitHub Gist approval + username + revocation + auto-restart + native @all
"""

import subprocess, sys, os, time, asyncio, mimetypes, shutil, random, uuid, inspect, re, json, urllib.request, urllib.parse

# ============================================================
# 0. CONFIG — यहाँ भरें
# ============================================================
ADMIN_WHATSAPP_NUMBER = "917209101285"
APPROVED_KEYS_URL = "https://gist.githubusercontent.com/YOUR_USER/YOUR_GIST_ID/raw/approved_keys.json"
CALLMEBOT_API_KEY = ""          # खाली छोड़ें = wa.me लिंक खुलेगा
KEY_FILE = "./nadeem_approval_key.json"
LICENSE_FILE = "./nadeem_license.json"

# ============================================================
DEFAULT_COUNTRY_CODE = "91"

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
                  box=box.SQUARE, border_style="bright_cyan", width=width or BOX_WIDTH, expand=False)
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
        out = cap.get(); sys.stdout.write(out); sys.stdout.flush()
        return max(1, out.count("\n"))
    except Exception:
        return 1

# ============================================================
# APPROVAL SYSTEM
# ============================================================
def get_device_name():
    try:
        out = subprocess.getoutput("getprop ro.product.model").strip()
        if out and len(out) >= 2 and out.lower() != "unknown":
            return out[:40]
    except Exception: pass
    try:
        import platform
        h = platform.node()
        if h and len(h) >= 2: return h[:40]
    except Exception: pass
    return "Unknown Device"

def get_or_create_approval_code():
    try:
        device = get_device_name()
        if os.path.isfile(KEY_FILE):
            with open(KEY_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            code = str(data.get("code", "")).strip()
            if len(code) == 15 and code.isdigit():
                if data.get("device") != device:
                    data["device"] = device
                    with open(KEY_FILE, "w", encoding="utf-8") as f:
                        json.dump(data, f, ensure_ascii=False)
                return code
        code = str(random.randint(10**14, 10**15 - 1))
        with open(KEY_FILE, "w", encoding="utf-8") as f:
            json.dump({"code": code, "device": device, "created": int(time.time())}, f, ensure_ascii=False)
        return code
    except Exception:
        return str(random.randint(10**14, 10**15 - 1))

def _extract_codes(approved_list):
    codes = []
    for item in approved_list:
        if isinstance(item, dict):
            c = str(item.get("code", "")).strip()
            if c: codes.append(c)
        else:
            c = str(item).strip()
            if c: codes.append(c)
    return codes

def send_approval_request(code, force=False):
    if not force:
        try:
            if os.path.isfile(KEY_FILE):
                with open(KEY_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                last_sent = int(data.get("last_sent", 0))
                if last_sent and int(time.time()) - last_sent < 1800:
                    mins = (int(time.time()) - last_sent) // 60
                    console.print(f"[dim]⏳ Request {mins} min पहले भेजी गई। 30 min बाद auto-resend।[/dim]")
                    return
        except Exception: pass

    device = get_device_name()
    msg = f"ASSALAMU ALAIKUM NADEEM BROTHER PLEASE MY KEY APPROVAL {code} | DEVICE: {device}"
    encoded = urllib.parse.quote(msg)

    if CALLMEBOT_API_KEY.strip():
        try:
            url = f"https://api.callmebot.com/whatsapp.php?phone=+{ADMIN_WHATSAPP_NUMBER}&text={encoded}&apikey={CALLMEBOT_API_KEY.strip()}"
            urllib.request.urlopen(url, timeout=10)
            console.print("[bold bright_green]✅ APPROVAL REQUEST SENT VIA CALLMEBOT[/bold bright_green]")
        except Exception as e:
            console.print(f"[dim yellow]⚠ CALLMEBOT FAILED: {e}[/dim yellow]")
    else:
        wa_url = f"https://wa.me/{ADMIN_WHATSAPP_NUMBER}?text={encoded}"
        try:
            if shutil.which("termux-open-url"):
                subprocess.run(["termux-open-url", wa_url], timeout=15)
            else:
                console.print(f"[bold bright_cyan]👉 OPEN LINK & SEND:[/bold bright_cyan]\n{wa_url}")
        except Exception:
            console.print(f"[bold bright_cyan]👉 OPEN LINK & SEND:[/bold bright_cyan]\n{wa_url}")

    try:
        data = {}
        if os.path.isfile(KEY_FILE):
            with open(KEY_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
        data["last_sent"] = int(time.time())
        with open(KEY_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
    except Exception: pass

def check_remote_status(code):
    if APPROVED_KEYS_URL and "YOUR_USER" not in APPROVED_KEYS_URL:
        try:
            req = urllib.request.Request(APPROVED_KEYS_URL, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                raw = resp.read().decode("utf-8", errors="ignore")
            data = json.loads(raw)
            approved = data.get("approved", []) if isinstance(data, dict) else data
            return code in _extract_codes(approved)
        except Exception:
            return None
    return None

def save_license(code):
    try:
        with open(LICENSE_FILE, "w", encoding="utf-8") as f:
            json.dump({"code": code, "approved": True, "approved_at": int(time.time()),
                       "last_verified": int(time.time()), "device": get_device_name()}, f, ensure_ascii=False)
    except Exception: pass

def is_code_approved(code):
    remote = check_remote_status(code)
    if remote is True:
        save_license(code); return "approved"
    if remote is False:
        if os.path.isfile(LICENSE_FILE):
            try: os.remove(LICENSE_FILE)
            except Exception: pass
            return "revoked"
        return "not_approved"
    if os.path.isfile(LICENSE_FILE):
        try:
            with open(LICENSE_FILE, "r", encoding="utf-8") as f:
                lic = json.load(f)
            if str(lic.get("code")) == code and lic.get("approved") is True:
                return "approved_cached"
        except Exception: pass
    return "not_approved"

def approval_gate():
    code = get_or_create_approval_code()
    device = get_device_name()
    console.print()
    dline()
    console.print(f"[bold bright_yellow]🔐 15-DIGIT APPROVAL KEY:[/bold bright_yellow] [bold white on blue]  {code}  [/bold white on blue]")
    console.print(f"[bold bright_yellow]📱 DEVICE:[/bold bright_yellow] [bold bright_cyan]{device}[/bold bright_cyan]")
    sline()

    status = is_code_approved(code)
    if status in ("approved", "approved_cached"):
        tag = "CACHED ✅" if status == "approved_cached" else "REMOTE ✅"
        console.print(f"[bold bright_green]✅ LICENSE APPROVED ({tag}) — WELCOME NADEEM BROTHER![/bold bright_green]")
        dline(); return True
    if status == "revoked":
        console.print("[bold bright_red]⚠️ ADMIN ने APPROVAL हटा दिया। नई request भेजी जा रही है...[/bold bright_red]")
        send_approval_request(code, force=True)
    else:
        console.print("[bold bright_yellow]📨 APPROVAL REQUEST भेजी जा रही है ADMIN (+917209101285) को...[/bold bright_yellow]")
        send_approval_request(code)
    sline()

    frames = ["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"]
    i = 0
    while True:
        try:
            st = is_code_approved(code)
            if st in ("approved", "approved_cached"):
                sys.stdout.write("\r" + " " * TERM_W + "\r"); sys.stdout.flush()
                console.print("[bold bright_green]✅ APPROVAL RECEIVED! UNLOCKING TOOL...[/bold bright_green]")
                dline(); return True
            sys.stdout.write(f"\r{Fore.LIGHTCYAN_EX}{frames[i%10]} {Fore.LIGHTYELLOW_EX}WAITING FOR ADMIN APPROVAL ({code})... [Ctrl+C=Quit]{Style.RESET_ALL}")
            sys.stdout.flush(); i += 1; time.sleep(0.3)
        except KeyboardInterrupt:
            print(); console.print("[bold bright_red]❌ APPROVAL REQUIRED. TOOL LOCKED.[/bold bright_red]")
            return False

# ============================================================
# INPUT / HELPERS
# ============================================================
def stylish_input(label, color="bright_green"):
    try:
        lbl = str(label).upper()
        console.print(f"[{color}]╭─[ ⚡ {lbl} ][/{color}]", soft_wrap=True)
        return console.input(f"[bold {color}]╰─➤ [/bold {color}]").strip()
    except Exception:
        return ""

def format_phone_number(raw):
    try:
        digits = "".join(c for c in re.sub(r"\s+", "", str(raw)) if c.isdigit())
        if not digits: return ""
        if digits.startswith("00"): digits = digits[2:]
        if len(digits) == 10: digits = DEFAULT_COUNTRY_CODE + digits
        elif len(digits) == 11 and digits.startswith("0"): digits = DEFAULT_COUNTRY_CODE + digits[1:]
        elif digits.startswith("0") and len(digits) > 11:
            digits = digits[1:]
            if len(digits) == 10: digits = DEFAULT_COUNTRY_CODE + digits
        return digits
    except Exception: return ""

def split_number_tokens(raw_str):
    if not raw_str: return []
    return [x.strip() for x in re.split(r"[_,;\s|/\-]+", str(raw_str)) if x.strip()]

def parse_multiple_numbers(raw_str):
    nums = []
    for t in split_number_tokens(raw_str):
        n = format_phone_number(t)
        if len(n) >= 10 and n not in nums: nums.append(n)
    return nums

# ============================================================
# SPLASH / LOGO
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
RAINBOW = [Fore.RED, Fore.YELLOW, Fore.GREEN, Fore.CYAN, Fore.BLUE, Fore.MAGENTA, Fore.LIGHTRED_EX, Fore.LIGHTCYAN_EX]

def show_stylish_splash():
    clear_screen(); print()
    try:
        console.print(Align.center(Text("✦ ═══════════════════════════════════════════ ✦", style="bold bright_magenta")))
        console.print(Align.center(Text("🚀 INITIALIZING NADEEM ULTRA ENGINE v10.0 🚀", style="bold bright_cyan")))
        console.print(Align.center(Text("✦ ═══════════════════════════════════════════ ✦", style="bold bright_magenta")))
    except Exception: pass
    print()
    for line, color in zip(NADEEM_LOGO, RAINBOW):
        sys.stdout.write(color + Style.BRIGHT + line + Style.RESET_ALL + "\n"); sys.stdout.flush(); time.sleep(0.03)
    print()
    try:
        console.print(Align.center(Text("✦ ═══════════════════════════════════════════ ✦", style="bold bright_magenta")))
        console.print(Align.center(Text("⚡ WHATSAPP PAIRING & BULK SENDER ⚡", style="bold bright_magenta")))
        console.print(Align.center(Text("✦ ═══════════════════════════════════════════ ✦", style="bold bright_magenta")))
        console.print(Align.center(Text("✦ APPROVAL LOCKED • NATIVE @ALL • AUTO-RESTART ✦", style="bold bright_yellow")))
    except Exception: pass
    dline(); time.sleep(0.2)

def show_logo(fast=False):
    clear_screen(); print()
    for line, color in zip(NADEEM_LOGO, RAINBOW):
        sys.stdout.write(color + Style.BRIGHT + line + Style.RESET_ALL + "\n")
    print()
    try:
        console.print(Align.center(Text("✦ ═══════════════════════════════════════════ ✦", style="bold bright_magenta")))
        console.print(Align.center(Text("⚡ WHATSAPP PAIRING & BULK SENDER ⚡", style="bold bright_magenta")))
        console.print(Align.center(Text("✦ ═══════════════════════════════════════════ ✦", style="bold bright_magenta")))
        console.print(Align.center(Text("✦ POWERED BY NADEEM - v10.0 ✦", style="bold bright_cyan")))
    except Exception: pass
    dline(); print()

# ============================================================
# ANIMATIONS
# ============================================================
def loading_bar(msg, dur=0.8):
    msg = str(msg).upper()
    try:
        with Progress(SpinnerColumn(style="bright_magenta"),
                      TextColumn("[bold bright_cyan]{task.description}"),
                      BarColumn(bar_width=None, complete_style="bright_green", finished_style="bright_green"),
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
            sys.stdout.write(f"\r{Fore.LIGHTCYAN_EX}{frames[i%len(frames)]}{Style.RESET_ALL} {Fore.LIGHTYELLOW_EX}{msg}{Style.RESET_ALL}")
            sys.stdout.flush(); i += 1; time.sleep(0.08)
        sys.stdout.write("\r" + " " * (len(msg) + 12) + "\r"); sys.stdout.flush()
    except Exception: pass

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

# ============================================================
# INPUT HELPERS
# ============================================================
def get_phone():
    console.print("[bold bright_yellow]📱 ENTER WHATSAPP NUMBER (COUNTRY CODE OPTIONAL)[/bold bright_yellow]")
    sline()
    while True:
        raw = stylish_input("NUMBER", color="bright_green")
        num = format_phone_number(raw)
        if len(num) >= 10:
            console.print(f"[dim bright_cyan]📞 FORMATTED: +{num}[/dim bright_cyan]")
            return num
        console.print("[bold red]❌ INVALID NUMBER.[/bold red]")

def ask_header_name():
    v = stylish_input("HEADER NAME (OPTIONAL)", color="bright_yellow"); sline(); return v

def ask_last_name():
    v = stylish_input("LAST NAME / FOOTER (OPTIONAL)", color="bright_yellow"); sline(); return v

def ask_speed():
    while True:
        v = stylish_input("SPEED IN SECONDS (E.G. 1.0)", color="bright_yellow")
        try:
            s = float(v)
            if s >= 0: sline(); return s
        except Exception: pass
        console.print("[bold red]❌ INVALID SPEED.[/bold red]")

def ask_target_numbers():
    console.print("[bold bright_yellow]📱 ENTER TARGET NUMBER(S) — MULTIPLE ALLOWED[/bold bright_yellow]")
    sline()
    while True:
        raw = stylish_input("TARGET NUMBER(S)", color="bright_green")
        nums = parse_multiple_numbers(raw)
        if nums:
            console.print(f"[dim bright_cyan]📞 TARGETS ({len(nums)}): {', '.join('+'+n for n in nums)}[/dim bright_cyan]")
            sline(); return nums
        console.print("[bold red]❌ INVALID.[/bold red]")

def ask_mention_target():
    console.print("[bold bright_yellow]👤 MENTION TARGET (OPTIONAL)[/bold bright_yellow]")
    console.print("[dim bright_cyan]'ALL' FOR @ALL | BLANK = NONE[/dim bright_cyan]")
    sline()
    raw = stylish_input("MENTION", color="bright_cyan")
    if not raw: sline(); return ("none", None)
    if raw.strip().lower() == "all": sline(); return ("all", None)
    nums = parse_multiple_numbers(raw)
    if nums: sline(); return ("multi", nums)
    sline(); return ("none", None)

# ============================================================
# FILE PICKER
# ============================================================
def normalize_android_path(path):
    try:
        p = path.strip().strip('"').strip("'")
        if p.startswith("storage/"): p = "/" + p
        if p.startswith("/storage/emulated/O/"): p = "/storage/emulated/0/" + p[len("/storage/emulated/O/"):]
        elif p.startswith("/storage/emulated/o/"): p = "/storage/emulated/0/" + p[len("/storage/emulated/o/"):]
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
            if head[8:12] in [b"isom", b"mp42", b"avc1", b"3gp4", b"3gp5", b"mp41"]: return "video", ".mp4"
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
    candidates = [start_dir, "/storage/emulated/0", os.path.expanduser("~/storage/downloads"),
                  "/sdcard/Download", "/sdcard/WhatsApp/Media/WhatsApp Images",
                  "/sdcard/WhatsApp/Media/WhatsApp Documents", "/sdcard/Pictures", "/sdcard/Movies", os.path.expanduser("~")]
    cur = next((c for c in candidates if c and os.path.isdir(c)), os.getcwd())
    while True:
        try:
            lines_printed = capture_and_print(f"[bold bright_cyan]📂 BROWSER: {cur}[/bold bright_cyan]")
            try: entries = sorted(os.listdir(cur))
            except Exception: entries = []
            dirs = [e for e in entries if os.path.isdir(os.path.join(cur, e)) and not e.startswith(".")]
            files = [e for e in entries if os.path.isfile(os.path.join(cur, e)) and not e.startswith(".")]
            rows, items = [], []
            if cur != "/": rows.append(("0", "..", "UP")); items.append(("dir", os.path.dirname(cur)))
            for d in dirs[:30]: rows.append((str(len(items)), d[:28], "FOLDER")); items.append(("dir", os.path.join(cur, d)))
            for fn in files[:40]:
                full = os.path.join(cur, fn)
                try: sz = os.path.getsize(full)
                except Exception: sz = 0
                rows.append((str(len(items)), fn[:28], f"{sz//1024} KB")); items.append(("file", full))
            if not rows:
                nxt = normalize_android_path(stylish_input("PATH (OR 'Q')", color="bright_yellow"))
                clear_last_lines(lines_printed + 1)
                if nxt.lower() == "q": return None
                if os.path.isdir(nxt): cur = nxt
                continue
            lines_printed += capture_and_print(make_table("📁 CHOOSE FILE",
                                     [("#","dim"),("NAME","bright_cyan"),("TYPE/SIZE","bright_green")], rows))
            lines_printed += capture_and_print(f"[dim bright_cyan]{LINE}[/dim bright_cyan]")
            sel = stylish_input("SELECT # (OR 'Q')", color="bright_green")
            clear_last_lines(lines_printed + 1)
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
        if not (os.path.exists("/data/data/com.termux") and shutil.which("termux-storage-get")): return None
        temp_path = os.path.join(os.getcwd(), f"picked_{int(time.time())}.bin")
        proc = subprocess.run(["termux-storage-get", temp_path], timeout=180)
        if proc.returncode == 0 and os.path.isfile(temp_path) and os.path.getsize(temp_path) > 0:
            ftype, ext = detect_file_type(temp_path)
            new_path = os.path.join(os.getcwd(), f"picked_{int(time.time())}{ext}")
            try: os.rename(temp_path, new_path)
            except Exception: new_path = temp_path
            return new_path
    except Exception: pass
    return None

def pick_file_termux(desc="ENTER MESSAGE FILE"):
    while True:
        try:
            console.print(f"[bold bright_yellow]📂 {str(desc).upper()}[/bold bright_yellow]")
            console.print(f"[dim bright_cyan]DEFAULT: {DEFAULT_EMOJI_FILE}[/dim bright_cyan]")
            raw = stylish_input("FILE (ENTER=DEFAULT, P=PICKER, B=BROWSER)", color="bright_green")
            path = None; mode = "direct"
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
                labels = {"text":"TXT","image":"IMAGE","video":"VIDEO","audio":"AUDIO","document":"DOC"}
                console.print(f"[bold bright_green]✅ {labels.get(ftype, ftype.upper())} FILE UPLOAD SUCCESSFUL[/bold bright_green]")
                sline(); return path
            if mode == "direct": clear_last_lines(3)
            console.print("[bold bright_red]❌ FILE NOT FOUND.[/bold bright_red]")
        except Exception: continue

def load_message_payload():
    try:
        path = pick_file_termux("ENTER MESSAGE FILE")
        if not path: return {'lines':[],'body':'','path':None,'type':None,'mime':None,'filename':None}
        ftype, _ = detect_file_type(path)
        if ftype == "text":
            try:
                with open(path, "r", encoding="utf-8", errors="ignore") as f: content = f.read()
                lines = [l.strip() for l in content.splitlines() if l.strip()]
                if not lines: lines = ["(EMPTY FILE)"]
                console.print(f"[dim bright_cyan]📄 {len(lines)} VALID LINES LOADED[/dim bright_cyan]")
                sline()
                return {'lines': lines, 'body':'', 'path':None, 'type':'text', 'mime':None, 'filename': os.path.basename(path)}
            except Exception as e:
                console.print(f"[bold bright_red]❌ CANNOT READ: {e}[/bold bright_red]")
                return {'lines':[],'body':'','path':None,'type':None,'mime':None,'filename':None}
        mime = mimetypes.guess_type(path)[0] or {"image":"image/jpeg","video":"video/mp4","audio":"audio/mpeg"}.get(ftype,"application/octet-stream")
        return {'lines':[],'body':'','path':path,'type':ftype,'mime':mime,'filename':os.path.basename(path)}
    except Exception:
        return {'lines':[],'body':'','path':None,'type':None,'mime':None,'filename':None}

# ============================================================
# GROUP HELPERS
# ============================================================
def parse_group_obj(g, fallback_id=None):
    try:
        if isinstance(g, dict):
            gid = g.get("id") or g.get("jid") or g.get("group_id") or fallback_id
            gname = g.get("subject") or g.get("name") or g.get("title") or g.get("notify")
        else:
            gid = getattr(g,"id",None) or getattr(g,"jid",None) or getattr(g,"group_id",None) or fallback_id
            gname = getattr(g,"subject",None) or getattr(g,"name",None) or getattr(g,"title",None)
        if gid and "@g.us" in str(gid): return str(gid), str(gname or gid)
    except Exception: pass
    return None, None

def extract_participants_from_group_obj(g):
    participants = []
    try:
        p_list = g.get("participants") if isinstance(g, dict) else getattr(g,"participants",None)
        if not p_list and isinstance(g, dict): p_list = g.get("members")
        if not p_list and not isinstance(g, dict): p_list = getattr(g,"members",None)
        if p_list:
            for p in p_list:
                if isinstance(p, dict): jid = p.get("id") or p.get("jid") or p.get("user")
                else: jid = getattr(p,"id",None) or getattr(p,"jid",None) or getattr(p,"user",None)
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
    for mn in ("group_metadata","fetch_group_metadata","get_group_metadata","get_group_info","fetch_group_info"):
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
        creds = getattr(client,"creds",None) or getattr(client,"auth_state",None)
        if creds:
            me = getattr(creds,"me",None) or (creds.get("me") if isinstance(creds,dict) else None)
            if me:
                if isinstance(me, dict): return str(me.get("id","")).split(":")[0]
                return str(getattr(me,"id","")).split(":")[0]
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
# PAIRING & CONNECT
# ============================================================
class AppState:
    def __init__(self):
        self.client = None; self.live_groups = {}; self.phone = None
        self.user_name = "NOT CONNECTED"; self.connected = False
        self.already_paired = os.path.isfile("./nadeem_auth/creds.json")

async def connect_whatsapp(phone_number=None, mode="pair", state=None):
    from pyleys import Devices, SocketConfig, make_wa_client
    auth_dir = "./nadeem_auth"; os.makedirs(auth_dir, exist_ok=True)
    console.print("[bold bright_cyan]🔗 CONNECTING TO WHATSAPP...[/bold bright_cyan]"); sline()
    try:
        client = await make_wa_client(auth_folder=auth_dir,
            config=SocketConfig(browser=Devices.mac_os.chrome(), country_code="IN"))
    except Exception as e:
        console.print(f"[bold red]❌ CLIENT INIT FAILED: {e}[/bold red]"); return None, {}
    paired = asyncio.Event(); live_groups = {}; code_lock = asyncio.Lock(); code_sent = False

    def add_live_groups(items):
        try:
            if not items: return
            if isinstance(items, dict): items = list(items.values())
            for g in items:
                gid, gname = parse_group_obj(g)
                if gid: live_groups[gid] = {"id":gid,"name":gname,"participants":extract_participants_from_group_obj(g)}
        except Exception: pass

    for ev in ["groups.upsert","groups.update","groups.replace","chats.set","chats.upsert","messaging-history.set"]:
        try: client.on(ev, lambda data: add_live_groups(data))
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
                    console.print(f"[bold bright_green]✅ PAIRING CODE:[/bold bright_green] [bold white on blue]  {str(code).upper()}  [/bold white on blue]"); sline()
                else:
                    console.print("[bold red]❌ CODE WAS NONE.[/bold red]"); code_sent = False
            except Exception as e:
                console.print(f"[bold red]❌ PAIRING FAILED: {e}[/bold red]"); code_sent = False

    async def on_update(update):
        try:
            conn = update.get("connection") if isinstance(update,dict) else getattr(update,"connection",None)
            qr = update.get("qr") if isinstance(update,dict) else getattr(update,"qr",None)
            if conn and str(conn).lower() == "open": paired.set()
            if qr and mode == "pair" and phone_number and not code_sent: await request_code_once()
        except Exception: pass

    try: client.on("connection.update", on_update)
    except Exception: pass
    try: asyncio.create_task(client.connect())
    except Exception as e:
        console.print(f"[bold red]❌ CONNECT FAILED: {e}[/bold red]"); return None, {}
    if mode == "pair" and phone_number:
        await asyncio.sleep(3)
        if not code_sent: await request_code_once()
    try: await asyncio.wait_for(paired.wait(), timeout=180)
    except asyncio.TimeoutError:
        console.print("[bold red]❌ TIMEOUT.[/bold red]"); return None, {}
    await asyncio.sleep(6)
    user_name = extract_user_name(client)
    if state:
        state.user_name = user_name; state.connected = True; state.client = client; state.live_groups.update(live_groups)
    return client, live_groups

async def auto_ensure_connected(state):
    if state.client and state.connected: return True
    if not os.path.isfile(os.path.join("./nadeem_auth","creds.json")):
        console.print("[bold bright_red]❌ NO SAVED PAIRING! USE OPTION 1.[/bold bright_red]"); sline(); return False
    console.print("[bold bright_yellow]🔄 AUTO-CONNECTING...[/bold bright_yellow]"); sline()
    client, groups = await connect_whatsapp(phone_number=None, mode="reconnect", state=state)
    if client:
        clear_screen(); show_logo(fast=True)
        console.print("[bold bright_green]✅ SAVED SESSION CONNECTED[/bold bright_green]")
        console.print(f"[bold bright_yellow]👤 WHATSAPP NAME:[/bold bright_yellow] [bold bright_cyan]{state.user_name}[/bold bright_cyan]")
        dline(); return True
    console.print("[bold bright_red]❌ AUTO-CONNECT FAILED.[/bold bright_red]"); sline(); return False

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
# CORE SEND
# ============================================================
def build_caption(header, body, last):
    parts = [p for p in (header, body, last) if p and str(p).strip()]
    return " ".join(parts)

async def reset_signal_session(client, jid):
    try:
        auth = getattr(client,"auth_state",None) or getattr(client,"authState",None)
        if auth and hasattr(auth,"keys") and auth.keys:
            keys = auth.keys
            if hasattr(keys,"set"):
                try:
                    await keys.set({"session":{jid:None},"sender-key":{jid:None},"sender-key-memory":{jid:None},"device-list":{jid:None}})
                except Exception: pass
        store = getattr(client, "store", None)
        if store and hasattr(store,"contacts") and isinstance(store.contacts, dict):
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
                except Exception:
                    try:
                        res = fn([jid])
                        if asyncio.iscoroutine(res): await asyncio.wait_for(res, timeout=8)
                    except Exception: pass
    except Exception: pass

async def invoke_send_any(client, jid, payload, nonce=None):
    send_fns = []
    for name in ("send_message","sendMessage"):
        fn = getattr(client, name, None)
        if callable(fn): send_fns.append(fn)
    if not send_fns: return False
    for fn in send_fns:
        attempts = [lambda f=fn: f(jid, payload), lambda f=fn: f(jid=jid, message=payload), lambda f=fn: f(jid=jid, content=payload)]
        if nonce: attempts.append(lambda f=fn: f(jid, payload, {"nonce": nonce}))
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
    await reset_signal_session(client, jid); await force_assert_sessions(client, jid); await asyncio.sleep(0.25)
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
        if mention_all: payload["mentionAll"] = True
        if mentions: payload["mentions"] = mentions
        return await invoke_send_any(client, jid, payload)
    payload = {"text": full_text}
    if mention_all: payload["mentionAll"] = True
    if mentions: payload["mentions"] = mentions
    return await invoke_send_any(client, jid, payload)

# ============================================================
# SEND LOOP
# ============================================================
async def send_payload_once(client, jid, target_name, header, payload, last, speed,
                            mention_target=None, mention_type="none", group_participants=None):
    target_u = str(target_name).upper(); lines = payload.get('lines', [])
    mentions = None; mention_all = False; mention_prefix = ""; participant_jids = group_participants or []
    if mention_type in ("phone","multi") and mention_target:
        nums = mention_target if isinstance(mention_target, list) else [mention_target]
        mentions = []; prefixes = []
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
        line_idx = 0; count = 0; failed = 0
        await asyncio.sleep(0.8)
        try:
            while True:
                current_body = ""; attempts = 0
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
                        mentions=mentions, mention_all=mention_all, group_participants=participant_jids)
                except Exception as e:
                    success = False; console.print(f"[dim red]⚠ SEND ERROR: {e}[/dim red]")
                if not success: failed += 1; console.print(f"[bold bright_red]❌ FAILED #{count}[/bold bright_red]")
                sline()
                if speed > 0:
                    try: await asyncio.sleep(speed)
                    except asyncio.CancelledError: raise
                    except Exception: pass
        except (KeyboardInterrupt, asyncio.CancelledError):
            print(); dline()
            console.print(make_panel(
                f"[bold bright_yellow]⏹ STOPPED[/bold bright_yellow]\n"
                f"[bright_cyan]SENT:[/bright_cyan] [bold bright_green]{count-failed}[/bold bright_green] | "
                f"[bright_cyan]FAILED:[/bright_cyan] [bold bright_red]{failed}[/bold bright_red] | "
                f"[bright_cyan]TOTAL:[/bright_cyan] [bold bright_white]{count}[/bold bright_white]",
                border_style="bright_yellow", title="SUMMARY"))
            dline()
        except Exception as e: console.print(f"[dim red]⚠ LOOP ERROR: {e}[/dim red]")
    else:
        full_text = mention_prefix + build_caption(header, '', last)
        console.print(f"[bold bright_green]📤 SENDING MEDIA → {target_u}[/bold bright_green]", soft_wrap=True)
        if full_text: console.print(Text(f"   {full_text}", style="bright_green"), soft_wrap=True)
        try:
            success = await send_with_animation(client, jid, full_text, payload.get('path'), payload.get('type'), payload.get('mime'), "MEDIA",
                mentions=mentions, mention_all=mention_all, group_participants=participant_jids)
        except Exception: success = False
        if not success: console.print("[bold bright_red]❌ MEDIA FAILED[/bold bright_red]")
        sline()

# ============================================================
# MAIN MENU
# ============================================================
def build_main_menu_renderable(state):
    status_color = "bright_green" if state.connected else "bright_red"
    status_text = f"CONNECTED ➤ {state.user_name}" if state.connected else "NOT CONNECTED"
    tbl = Table(box=box.SQUARE, show_header=False, show_edge=True, border_style="bright_cyan", expand=True, padding=(0,1))
    tbl.add_column(justify="center", ratio=1); tbl.add_column(justify="center", ratio=1); tbl.add_column(justify="center", ratio=1)
    tbl.add_row(
        "[bold bright_green]1.[/bold bright_green] [bold bright_white]📱 PAIR WHATSAPP & LOGIN[/bold bright_white]",
        "[bold bright_green]2.[/bold bright_green] [bold bright_white]📤 SEND BULK TO DIRECT NUMBER[/bold bright_white]",
        "[bold bright_green]3.[/bold bright_green] [bold bright_white]👥 SEND BULK TO WHATSAPP GROUP[/bold bright_white]")
    content = Group(
        Align.center(Text("⚡ NADEEM WHATSAPP SENDER v10.0 ⚡", style="bold bright_magenta")),
        Text.from_markup(f"[bright_cyan]STATUS:-[/bright_cyan] [{status_color}]{status_text.upper()}[/{status_color}]"),
        Text(""), tbl, Text(""),
        Align.center(Text("💡 TYPE 'Q' OR CTRL+C TO EXIT", style="bold bright_yellow")))
    return Panel(content, title="[bold bright_yellow]⚡ MAIN MENU ⚡[/bold bright_yellow]",
                 border_style="bright_magenta", padding=(0,1), width=BOX_WIDTH, expand=False)

async def main_menu(state):
    while True:
        try:
            dline(); menu_lines = capture_and_print(build_main_menu_renderable(state)); sline()
            choice = stylish_input("SELECT OPTION (1-3)", color="bright_green").lower()
            clear_last_lines(menu_lines + 2)
        except (KeyboardInterrupt, EOFError):
            console.print("\n[bold bright_yellow]👋 EXITING...[/bold bright_yellow]"); break
        except Exception: continue

        if choice == "1":
            try:
                phone = get_phone(); state.phone = phone
                creds_path = os.path.join("./nadeem_auth","creds.json")
                if os.path.isfile(creds_path):
                    shutil.rmtree("./nadeem_auth", ignore_errors=True)
                    os.makedirs("./nadeem_auth", exist_ok=True)
                client, groups = await connect_whatsapp(phone_number=phone, mode="pair", state=state)
                if client:
                    state.user_name = extract_user_name(client)
                    clear_screen(); show_logo(fast=True)
                    console.print("[bold bright_green]✅ YOUR WHATSAPP CONNECT SUCCESSFUL[/bold bright_green]")
                    console.print(f"[bold bright_yellow]👤 WHATSAPP NAME:[/bold bright_yellow] [bold bright_cyan]{state.user_name}[/bold bright_cyan]")
                    dline(); await asyncio.sleep(1.2); clear_screen(); show_logo(fast=True)
                else:
                    console.print("[bold bright_red]❌ PAIRING FAILED.[/bold bright_red]"); sline()
            except Exception as e: console.print(f"[dim red]⚠ ERROR: {e}[/dim red]")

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
            except Exception as e: console.print(f"[dim red]⚠ ERROR: {e}[/dim red]")

        elif choice == "3":
            try:
                if not await auto_ensure_connected(state): continue
                console.print("[bold bright_yellow]⏳ FETCHING GROUPS...[/bold bright_yellow]", soft_wrap=True)
                neon_spinner("LOADING GROUPS", 1.0)
                groups = await fetch_groups_smart(state.client, state.live_groups)
                if not groups:
                    console.print("[bold red]❌ NO GROUPS FOUND.[/bold red]"); sline(); continue
                rows = [(str(i), g["name"][:24], g["id"][:28]) for i, g in enumerate(groups, 1)]
                table_lines = capture_and_print(make_table("YOUR GROUPS",
                    [("#","dim"),("GROUP NAME","bright_cyan"),("GROUP UID","bright_green")], rows))
                table_lines += capture_and_print(f"[dim bright_cyan]{LINE}[/dim bright_cyan]")
                selected = None
                while not selected:
                    sel = stylish_input("SELECT GROUP # OR UID (OR 'Q')", color="bright_green")
                    clear_last_lines(table_lines + 1)
                    if sel.lower() == "q": break
                    if sel.isdigit():
                        idx = int(sel)
                        if 1 <= idx <= len(groups): selected = groups[idx-1]; break
                    for g in groups:
                        if sel == g["id"] or sel in g["id"]: selected = g; break
                    if not selected:
                        console.print("[bold bright_red]❌ INVALID.[/bold bright_red]")
                        table_lines = capture_and_print(make_table("YOUR GROUPS",
                            [("#","dim"),("GROUP NAME","bright_cyan"),("GROUP UID","bright_green")], rows))
                        table_lines += capture_and_print(f"[dim bright_cyan]{LINE}[/dim bright_cyan]")
                if not selected: continue
                console.print(f"[bold bright_green]✅ GROUP: {str(selected['name']).upper()}[/bold bright_green]"); sline()
                mention_type, mention_target = ask_mention_target()
                header = ask_header_name()
                payload = load_message_payload()
                speed = ask_speed()
                last = ask_last_name()
                await send_payload_once(state.client, selected["id"], selected["name"], header, payload, last, speed,
                    mention_target=mention_target, mention_type=mention_type, group_participants=selected.get("participants"))
            except Exception as e: console.print(f"[dim red]⚠ ERROR: {e}[/dim red]")

        elif choice == "q":
            console.print("[bold bright_yellow]👋 GOODBYE NADEEM![/bold bright_yellow]"); dline(); break
        else:
            console.print("[bold bright_red]❌ INVALID OPTION.[/bold bright_red]"); sline()

# ============================================================
# MAIN + AUTO-RESTART
# ============================================================
async def main():
    state = AppState()
    show_stylish_splash()
    if not approval_gate(): return
    loading_bar("INITIALIZING NADEEM ULTRA SYSTEM", 0.7)
    clear_screen(); show_logo(fast=True)
    try: await main_menu(state)
    except KeyboardInterrupt: console.print("\n[bold bright_red]⏹ STOPPED.[/bold bright_red]")
    except Exception as e: console.print(f"[bold bright_red]❌ ERROR: {e}[/bold bright_red]")

if __name__ == "__main__":
    while True:
        try:
            asyncio.run(main()); break
        except KeyboardInterrupt:
            print("\n👋 Manual Stop."); break
        except Exception as e:
            print(f"⚠ CRASH: {e} — 5 sec auto-restart..."); time.sleep(5)
