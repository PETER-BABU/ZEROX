#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NADEEM WHATSAPP PAIRING & BULK SENDER — ULTIMATE EDITION v10.1
UPDATES:
  ✅ MENTION SYSTEM — @NUMBER, MULTIPLE NUMBERS, @ALL (GROUP ONLY)
  ✅ RESUME SYSTEM — SAVES PROGRESS + MENTION CONFIG AFTER EVERY SEND
  ✅ TASK UPDATE SYSTEM — MENU OPTION 4 (RESUME / UPDATE / DELETE)
  ✅ STYLISH MESSAGE DISPATCH — NEON PANEL WITH MENTION INFO
  ✅ ALL v9 FEATURES PRESERVED (BLOCKED BYPASS, 16-HEX NONCE)
"""

import subprocess, sys, os, time, asyncio, mimetypes, shutil, random, uuid, inspect, json

# ============================================================
# 1. AUTO-INSTALL
# ============================================================
DEFAULT_COUNTRY_CODE = "91"
RESUME_FILE = "./nadeem_task.json"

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
# 3. RESUME / TASK STATE HELPERS
# ============================================================
def save_task_state(data):
    try:
        data["saved_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
        with open(RESUME_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

def load_task_state():
    try:
        if os.path.isfile(RESUME_FILE):
            with open(RESUME_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return None

def clear_task_state():
    try:
        if os.path.isfile(RESUME_FILE):
            os.remove(RESUME_FILE)
    except Exception:
        pass

def build_task_summary_renderable(task):
    mc = task.get("mention_cfg") or {}
    m_mode = str(mc.get("mode", "none")).upper()
    if mc.get("mention_all"):
        m_desc = "ALL (@ALL)"
    elif mc.get("numbers"):
        m_desc = ", ".join("@" + str(n) for n in mc["numbers"])
    else:
        m_desc = "NONE"

    rows = [
        ("MODE", str(task.get("mode", "DIRECT")).upper()),
        ("TARGET NAME", str(task.get("target_name", "UNKNOWN")).upper()),
        ("TARGET JID", str(task.get("target_jid", ""))[:34]),
        ("HEADER", (str(task.get("header", ""))[:40] or "(NONE)").upper()),
        ("FOOTER", (str(task.get("last", ""))[:40] or "(NONE)").upper()),
        ("SPEED", f"{task.get('speed', 1.0)} SEC"),
        ("MENTION MODE", m_mode),
        ("MENTIONS", m_desc[:42]),
        ("MESSAGE FILE", (str(task.get("msg_file", ""))[:40] or "(NONE)").upper()),
        ("LINE INDEX", str(task.get("line_idx", 0))),
        ("SENT", str(task.get("count", 0))),
        ("FAILED", str(task.get("failed", 0))),
        ("SAVED AT", str(task.get("saved_at", "UNKNOWN"))),
    ]
    tbl = Table(
        title="[bold bright_yellow]📌 SAVED TASK[/bold bright_yellow]",
        box=box.SQUARE,
        show_header=True,
        header_style="bold bright_magenta",
        border_style="bright_cyan",
        expand=False,
        width=BOX_WIDTH,
    )
    tbl.add_column("FIELD", style="bright_cyan")
    tbl.add_column("VALUE", style="bright_green")
    for k, v in rows:
        tbl.add_row(k.upper(), v)
    return tbl

# ============================================================
# 4. STYLISH INPUT LINE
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
# 5. AUTO COUNTRY CODE
# ============================================================
def format_phone_number(raw):
    try:
        digits = "".join(c for c in str(raw) if c.isdigit())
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

# ============================================================
# 6. SPLASH & LOGO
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
        console.print(Align.center(Text("🚀 INITIALIZING NADEEM ULTRA ENGINE v10.1 🚀", style="bold bright_cyan")))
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
        console.print(Align.center(Text("⚡ WHATSAPP PAIRING & BULK SENDER ⚡", style="bold bright_magenta")))
        console.print(Align.center(Text("✦ MENTION + RESUME + TASK UPDATE + STYLISH DISPATCH ✦", style="bold bright_yellow")))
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
        console.print(Align.center(Text("✅ SPLASH LOADED — WELCOME TO NADEEM v10.1 ✅", style="bold bright_green")))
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
        console.print(Align.center(Text("⚡ WHATSAPP PAIRING & BULK SENDER ⚡", style="bold bright_magenta")))
        console.print(Align.center(Text("✦ POWERED BY NADEEM — ULTIMATE EDITION v10.1 ✦", style="bold bright_cyan")))
    except Exception:
        pass
    dline()
    print()

# ============================================================
# 7. ANIMATIONS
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

async def display_stylish_send(count, target_u, full_text, mode="DIRECT", speed=0.0, mention_cfg=None):
    try:
        header_line = Text()
        header_line.append("📤 DISPATCH ", style="bold bright_yellow")
        header_line.append(f"#{count}", style="bold bright_green")
        header_line.append("  ➜  ", style="bold bright_magenta")
        header_line.append(str(target_u).upper(), style="bold bright_cyan")
        header_line.append(f"  [{str(mode).upper()}]", style="dim bright_yellow")

        body_line = Text(full_text, style="bold bright_green")

        meta_line = Text()
        if speed > 0:
            meta_line.append(f"⏱ WAIT: {speed} SEC", style="dim bright_cyan")
            meta_line.append("  |  ", style="dim bright_magenta")

        # Mention info
        if mention_cfg and mention_cfg.get("mode") != "none":
            if mention_cfg.get("mention_all"):
                meta_line.append("🏷 MENTION: ALL (@ALL)", style="bold bright_magenta")
            elif mention_cfg.get("numbers"):
                nums = ", ".join("@" + str(n) for n in mention_cfg["numbers"])
                meta_line.append(f"🏷 MENTION: {nums}", style="bold bright_magenta")
            meta_line.append("  |  ", style="dim bright_magenta")

        meta_line.append("📡 FORCE-SEND ENGINE ACTIVE", style="dim bright_cyan")

        content = Group(
            Align.center(header_line),
            Text(""),
            body_line,
            Text(""),
            Align.center(meta_line),
        )
        panel = Panel(
            content,
            border_style="bright_green",
            padding=(0, 2),
            width=BOX_WIDTH,
            expand=False,
            title="[bold bright_yellow]⚡ MESSAGE DISPATCH ⚡[/bold bright_yellow]",
        )
        console.print(panel, soft_wrap=True)
        sys.stdout.flush()
    except Exception:
        try:
            console.print(f"[bold bright_green]📤 SENDING #{count} → {target_u}[/bold bright_green]", soft_wrap=True)
            console.print(Text(f"   {full_text}", style="bright_green"), soft_wrap=True)
        except Exception:
            pass

async def send_with_animation(client, jid, full_text, media_path, media_type, mime, tag="", mention_cfg=None):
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
    return await send_message_raw(client, jid, full_text, media_path, media_type, mime, mention_cfg=mention_cfg)

# ============================================================
# 8. INPUT HELPERS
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

def ask_target_number():
    while True:
        raw = stylish_input("TARGET NUMBER (COUNTRY CODE OPTIONAL)", color="bright_green")
        num = format_phone_number(raw)
        if len(num) >= 10:
            console.print(f"[dim bright_cyan]📞 TARGET FORMATTED: +{num}[/dim bright_cyan]")
            sline()
            return num
        console.print("[bold red]❌ INVALID. DIGITS ONLY (10+).[/bold red]")

def ask_mention_number():
    while True:
        raw = stylish_input("MENTION NUMBER (COUNTRY CODE OPTIONAL)", color="bright_magenta")
        num = format_phone_number(raw)
        if len(num) >= 10:
            console.print(f"[dim bright_cyan]📞 MENTION FORMATTED: +{num}[/dim bright_cyan]")
            return num
        console.print("[bold red]❌ INVALID NUMBER. DIGITS ONLY (10+).[/bold red]")

def ask_mention_mode():
    """
    Ask user for mention configuration.
    Returns dict: {"mode": "none|single|multiple|all", "numbers": [...], "mention_all": bool}
    """
    console.print("[bold bright_magenta]🏷 MENTION MODE — GROUP MESSAGES ONLY[/bold bright_magenta]")
    console.print("[dim bright_cyan]N = NO MENTION | S = SINGLE NUMBER | M = MULTIPLE NUMBERS | A = MENTION ALL (@ALL)[/dim bright_cyan]")
    sline()
    while True:
        raw = stylish_input("MENTION MODE (N/S/M/A)", color="bright_magenta").lower()
        if raw in ("n", "", "none"):
            return {"mode": "none", "numbers": [], "mention_all": False}
        if raw == "a":
            return {"mode": "all", "numbers": [], "mention_all": True}
        if raw == "s":
            num = ask_mention_number()
            return {"mode": "single", "numbers": [num], "mention_all": False}
        if raw == "m":
            raw_nums = stylish_input("NUMBERS (COMMA-SEPARATED)", color="bright_green")
            nums = []
            for part in raw_nums.split(","):
                n = format_phone_number(part.strip())
                if len(n) >= 10:
                    nums.append(n)
            if nums:
                console.print(f"[dim bright_cyan]📞 MENTIONS: {', '.join('@' + n for n in nums)}[/dim bright_cyan]")
                sline()
                return {"mode": "multiple", "numbers": nums, "mention_all": False}
            console.print("[bold red]❌ NO VALID NUMBERS ENTERED.[/bold red]")
            continue
        console.print("[bold red]❌ INVALID. CHOOSE N / S / M / A.[/bold red]")

# ============================================================
# 9. FILE PICKER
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
                console.print(f"[bold bright_green]✅ {label} FILE UPLOAD SUCCESSFUL[/bold bright_green]")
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
                lines = []
                skipped = 0
                for l in raw_lines:
                    stripped = l.strip()
                    if stripped:
                        lines.append(stripped)
                    else:
                        skipped += 1
                if not lines:
                    lines = ["(EMPTY FILE)"]
                console.print(f"[dim bright_cyan]📄 {len(lines)} VALID LINES LOADED | {skipped} EMPTY LINES AUTO-SKIPPED[/dim bright_cyan]")
                sline()
                return {'lines': lines, 'body': '', 'path': path, 'type': 'text',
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

def reload_payload_from_file(path):
    if not path or not os.path.isfile(path):
        return None
    ftype, _ = detect_file_type(path)
    if ftype == "text":
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            lines = [l.strip() for l in content.splitlines() if l.strip()] or ["(EMPTY FILE)"]
            return {'lines': lines, 'body': '', 'path': path, 'type': 'text',
                    'mime': None, 'filename': os.path.basename(path)}
        except Exception:
            return None
    mime = mimetypes.guess_type(path)[0] or "application/octet-stream"
    return {'lines': [], 'body': '', 'path': path, 'type': ftype,
            'mime': mime, 'filename': os.path.basename(path)}

# ============================================================
# 10. GROUP EXTRACTION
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
    try:
        def add_raw(obj, fallback_id=None):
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

# ============================================================
# 11. USER NAME EXTRACTOR
# ============================================================
def extract_user_name(client):
    candidates = []
    try:
        for attr in ["user", "creds", "auth_state", "authState", "state", "store", "me"]:
            try:
                obj = getattr(client, attr, None)
                if not obj:
                    continue
                if isinstance(obj, dict):
                    for k in ("name", "notify", "verifiedName", "pushName", "id"):
                        if obj.get(k):
                            candidates.append(str(obj.get(k)))
                    me = obj.get("me")
                    if isinstance(me, dict):
                        for k in ("name", "notify", "verifiedName", "id"):
                            if me.get(k):
                                candidates.append(str(me.get(k)))
                else:
                    for k in ("name", "notify", "verifiedName", "pushName", "id"):
                        v = getattr(obj, k, None)
                        if v:
                            candidates.append(str(v))
                    me = getattr(obj, "me", None)
                    if me:
                        for k in ("name", "notify", "verifiedName", "id"):
                            v = getattr(me, k, None)
                            if v:
                                candidates.append(str(v))
            except Exception:
                pass
    except Exception:
        pass

    for c in candidates:
        c = c.strip()
        if c and c.lower() not in ("none", "null") and len(c) > 1:
            if not c.replace("@s.whatsapp.net", "").replace("@c.us", "").isdigit():
                return c.upper()
    return candidates[0].upper() if candidates else "WHATSAPP USER"

# ============================================================
# 12. PAIRING & AUTO-CONNECT
# ============================================================
class AppState:
    def __init__(self):
        self.client = None
        self.live_groups = {}
        self.phone = None
        self.user_name = "NOT CONNECTED"
        self.connected = False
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
                if str(conn).lower() == "open":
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

async def auto_ensure_connected(state):
    if state.client and state.connected:
        return True
    creds_path = os.path.join("./nadeem_auth", "creds.json")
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
        console.print(f"[bold bright_yellow]👤 WHATSAPP NAME:[/bold bright_yellow] [bold bright_cyan]{state.user_name}[/bold bright_cyan]")
        dline()
        return True
    console.print("[bold bright_red]❌ AUTO-CONNECT FAILED.[/bold bright_red]")
    sline()
    return False

# ============================================================
# 13. GROUP FETCH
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
                                        groups[gid] = {"id": gid, "name": gname}
                            elif isinstance(res, list):
                                for v in res:
                                    gid, gname = parse_group_obj(v)
                                    if gid:
                                        groups[gid] = {"id": gid, "name": gname}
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
# 14. MENTION HELPERS
# ============================================================
def build_mention_prefix(mention_cfg):
    """Returns '@NUM @NUM ' prefix for text body."""
    if not mention_cfg or mention_cfg.get("mode") in (None, "none", ""):
        return ""
    if mention_cfg.get("mention_all"):
        return "@all "
    nums = mention_cfg.get("numbers") or []
    if not nums:
        return ""
    return " ".join("@" + str(n) for n in nums) + " "

def build_mention_jids(mention_cfg):
    """Returns list of full JIDs for contextInfo.mentionedJid."""
    if not mention_cfg or mention_cfg.get("mention_all"):
        return []
    nums = mention_cfg.get("numbers") or []
    return [f"{n}@s.whatsapp.net" for n in nums]

def has_mentions(mention_cfg):
    if not mention_cfg:
        return False
    if mention_cfg.get("mention_all"):
        return True
    return bool(mention_cfg.get("numbers"))

# ============================================================
# 15. CORE SEND + BLOCKED BYPASS + MENTIONS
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

def build_text_payload_variants(jid, full_text, mention_cfg=None):
    """
    Builds multiple payload variants for Baileys/pyleys.
    If mention_cfg has mentions, includes `mentions` and contextInfo variants.
    """
    jids = build_mention_jids(mention_cfg)
    mention_all = bool(mention_cfg and mention_cfg.get("mention_all"))

    variants = []

    if mention_all:
        variants.append({"text": full_text, "mentionAll": True})
        variants.append({"text": full_text, "contextInfo": {"nonJidMentions": True}})
    elif jids:
        variants.append({"text": full_text, "mentions": jids})
        variants.append({"text": full_text, "contextInfo": {"mentionedJid": jids}})
        variants.append({"extendedTextMessage": {"text": full_text, "contextInfo": {"mentionedJid": jids}}})
    else:
        variants.append({"text": full_text})
        variants.append({"extendedTextMessage": {"text": full_text}})

    # deviceSentMessage bypass variant (always included)
    bypass_context = {"isForwarded": True}
    if jids:
        bypass_context["mentionedJid"] = jids
    if mention_all:
        bypass_context["nonJidMentions"] = True

    variants.append({
        "deviceSentMessage": {
            "destinationJid": jid,
            "message": {
                "extendedTextMessage": {
                    "text": full_text,
                    "contextInfo": bypass_context
                }
            }
        }
    })
    return variants

async def invoke_send_any(client, jid, payload, nonce):
    send_fns = []
    for name in ("send_message", "sendMessage"):
        fn = getattr(client, name, None)
        if callable(fn):
            send_fns.append(fn)
    if not send_fns:
        return False

    for fn in send_fns:
        try:
            sig = inspect.signature(fn)
            params = list(sig.parameters.keys())
        except Exception:
            params = []

        attempts = []
        if "jid" in params and ("content" in params or "message" in params):
            kw = {"content": payload} if "content" in params else {"message": payload}
            attempts.append(lambda f=fn, k=kw: f(jid=jid, **k, nonce=nonce))
            attempts.append(lambda f=fn, k=kw: f(jid=jid, **k))
        attempts.append(lambda f=fn: f(jid, payload, {"nonce": nonce}))
        attempts.append(lambda f=fn: f(jid, payload))
        attempts.append(lambda f=fn: f(jid=jid, message=payload))
        attempts.append(lambda f=fn: f(jid, payload, nonce))

        for call in attempts:
            try:
                res = call()
                if asyncio.iscoroutine(res):
                    await asyncio.wait_for(res, timeout=15)
                return True
            except Exception:
                continue
    return False

async def send_message_raw(client, jid, full_text, media_path, media_type, mime, mention_cfg=None):
    if not client:
        return False

    await reset_signal_session(client, jid)
    await force_assert_sessions(client, jid)
    await asyncio.sleep(0.25)

    for attempt in range(4):
        nonce = generate_valid_nonce()
        try:
            if media_path and media_type and os.path.isfile(media_path):
                try:
                    with open(media_path, "rb") as f:
                        data = f.read()
                except Exception:
                    await asyncio.sleep(1.0)
                    continue
                payload = {media_type: data}
                if media_type != "audio" and full_text:
                    payload["caption"] = full_text
                if media_type == "document":
                    payload["fileName"] = os.path.basename(media_path)
                    payload["mimetype"] = mime or "application/octet-stream"
                elif mime:
                    payload["mimetype"] = mime

                # Add mentions for media captions
                if has_mentions(mention_cfg):
                    jids = build_mention_jids(mention_cfg)
                    if jids:
                        payload["mentions"] = jids
                    if mention_cfg.get("mention_all"):
                        payload["mentionAll"] = True

                ok = await invoke_send_any(client, jid, payload, nonce)
                if ok:
                    if media_type == "audio" and full_text:
                        await invoke_send_any(client, jid, {"text": full_text}, generate_valid_nonce())
                    return True
            else:
                variants = build_text_payload_variants(jid, full_text, mention_cfg=mention_cfg)
                for idx, payload in enumerate(variants):
                    ok = await invoke_send_any(client, jid, payload, nonce)
                    if ok:
                        return True
                    if idx == 0:
                        await reset_signal_session(client, jid)
                        await force_assert_sessions(client, jid)
                        await asyncio.sleep(0.15)
        except Exception:
            pass
        await asyncio.sleep(1.2)
    return False

# ============================================================
# 16. SEND LOOP (WITH RESUME + MENTIONS + STYLISH)
# ============================================================
async def send_payload_once(client, jid, target_name, header, payload, last, speed,
                            mention_cfg=None, resume_state=None, mode="DIRECT"):
    target_u = str(target_name).upper()
    lines = payload.get('lines', [])

    line_idx = 0
    count = 0
    failed = 0
    if resume_state:
        line_idx = int(resume_state.get("line_idx", 0))
        count = int(resume_state.get("count", 0))
        failed = int(resume_state.get("failed", 0))
        console.print(f"[bold bright_cyan]🔁 RESUMING TASK — FROM LINE #{line_idx}, SENT={count}, FAILED={failed}[/bold bright_cyan]")
        sline()

    msg_file_path = payload.get("path") or (resume_state.get("msg_file") if resume_state else "") or ""
    mention_prefix = build_mention_prefix(mention_cfg)

    if lines:
        valid_lines = [ln for ln in lines if ln and str(ln).strip()]
        if not valid_lines:
            valid_lines = ["(EMPTY FILE)"]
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
                full_text = build_caption(header, mention_prefix + current_body, last)

                await display_stylish_send(count, target_u, full_text, mode=mode, speed=speed, mention_cfg=mention_cfg)

                try:
                    success = await send_with_animation(
                        client, jid, full_text, None, None, None, f"#{count}", mention_cfg=mention_cfg
                    )
                except Exception as e:
                    success = False
                    console.print(f"[dim red]⚠ SEND ERROR AUTO-SKIPPED: {e}[/dim red]")

                if not success:
                    failed += 1
                    console.print(f"[bold bright_red]❌ FAILED #{count} (AUTO-SKIP)[/bold bright_red]")

                save_task_state({
                    "mode": mode,
                    "target_jid": jid,
                    "target_name": target_name,
                    "header": header,
                    "last": last,
                    "speed": speed,
                    "msg_file": msg_file_path,
                    "mention_cfg": mention_cfg or {"mode": "none", "numbers": [], "mention_all": False},
                    "line_idx": line_idx,
                    "count": count,
                    "failed": failed,
                })

                sline()

                if speed > 0:
                    try:
                        await asyncio.sleep(speed)
                    except (KeyboardInterrupt, asyncio.CancelledError):
                        raise
                    except Exception:
                        pass

        except (KeyboardInterrupt, asyncio.CancelledError):
            print()
            dline()
            try:
                console.print(make_panel(
                    f"[bold bright_yellow]⏹ SENDING STOPPED — PROGRESS SAVED[/bold bright_yellow]\n"
                    f"[bright_cyan]SENT:[/bright_cyan] [bold bright_green]{count - failed}[/bold bright_green] | "
                    f"[bright_cyan]FAILED:[/bright_cyan] [bold bright_red]{failed}[/bold bright_red] | "
                    f"[bright_cyan]TOTAL:[/bright_cyan] [bold bright_white]{count}[/bold bright_white]\n\n"
                    f"[bold bright_cyan]💾 TASK SAVED: {RESUME_FILE}[/bold bright_cyan]\n"
                    f"[dim bright_cyan]USE MENU OPTION 4 TO RESUME OR UPDATE.[/dim bright_cyan]",
                    border_style="bright_yellow", title="SUMMARY"))
            except Exception:
                pass
            dline()
        except Exception as e:
            console.print(f"[dim red]⚠ LOOP AUTO-SKIPPED ERROR: {e}[/dim red]")
    else:
        full_text = build_caption(header, '', last)
        await display_stylish_send(1, target_u, full_text or "(MEDIA)", mode=mode, speed=0, mention_cfg=mention_cfg)
        try:
            success = await send_with_animation(
                client, jid, full_text,
                payload.get('path'), payload.get('type'), payload.get('mime'), "MEDIA",
                mention_cfg=mention_cfg
            )
        except Exception:
            success = False
        if not success:
            console.print(f"[bold bright_red]❌ MEDIA FAILED[/bold bright_red]")
        sline()
        clear_task_state()

# ============================================================
# 17. RESUME TASK HELPER
# ============================================================
async def resume_task_from_file(state, task):
    if not await auto_ensure_connected(state):
        return

    target_jid = task.get("target_jid", "")
    target_name = task.get("target_name", "UNKNOWN")
    header = task.get("header", "")
    last = task.get("last", "")
    speed = float(task.get("speed", 1.0))
    mode = task.get("mode", "DIRECT")
    msg_file = task.get("msg_file", "")
    mention_cfg = task.get("mention_cfg") or {"mode": "none", "numbers": [], "mention_all": False}

    payload = None
    if msg_file and os.path.isfile(msg_file):
        payload = reload_payload_from_file(msg_file)
        if payload:
            console.print(f"[bold bright_green]✅ MESSAGE FILE RELOADED[/bold bright_green]")
            sline()

    if not payload or not payload.get("lines"):
        console.print("[bold bright_yellow]⚠ MESSAGE FILE MISSING — PLEASE RE-PICK.[/bold bright_yellow]")
        sline()
        payload = load_message_payload()
        if not payload or not payload.get("lines"):
            console.print("[bold bright_red]❌ CANNOT RESUME WITHOUT MESSAGE FILE.[/bold bright_red]")
            sline()
            return

    await send_payload_once(
        state.client, target_jid, target_name, header, payload, last, speed,
        mention_cfg=mention_cfg, resume_state=task, mode=mode
    )

# ============================================================
# 18. MAIN MENU — 4 COLUMNS
# ============================================================
def build_main_menu_renderable(state):
    status_color = "bright_green" if state.connected else "bright_red"
    status_text = f"CONNECTED: {state.user_name}" if state.connected else "NOT CONNECTED"

    saved_task = load_task_state()
    task_indicator = ""
    if saved_task:
        task_indicator = (f"  [bold bright_yellow]📌 SAVED TASK: "
                          f"{saved_task.get('target_name', '?').upper()} "
                          f"(SENT={saved_task.get('count', 0)})[/bold bright_yellow]")

    tbl = Table(
        box=box.SQUARE,
        show_header=False,
        show_edge=True,
        border_style="bright_cyan",
        expand=True,
        padding=(0, 1)
    )
    tbl.add_column(justify="center", ratio=1)
    tbl.add_column(justify="center", ratio=1)
    tbl.add_column(justify="center", ratio=1)
    tbl.add_column(justify="center", ratio=1)

    tbl.add_row(
        "[bold bright_green]1.[/bold bright_green] [bold bright_white]📱 PAIR WHATSAPP[/bold bright_white]\n[dim bright_white]PAIR & LOGIN[/dim bright_white]",
        "[bold bright_green]2.[/bold bright_green] [bold bright_white]📤 SEND DIRECT[/bold bright_white]\n[dim bright_white]BULK TO NUMBER[/dim bright_white]",
        "[bold bright_green]3.[/bold bright_green] [bold bright_white]👥 SEND GROUP[/bold bright_white]\n[dim bright_white]BULK + MENTIONS[/dim bright_white]",
        "[bold bright_green]4.[/bold bright_green] [bold bright_white]📌 TASK MANAGER[/bold bright_white]\n[dim bright_white]RESUME / UPDATE[/dim bright_white]",
    )

    content = Group(
        Align.center(Text("⚡ NADEEM WHATSAPP SENDER v10.1 ⚡", style="bold bright_magenta")),
        Text.from_markup(f"[bright_cyan]STATUS:-[/bright_cyan] [{status_color}]{status_text.upper()}[/{status_color}]{task_indicator}"),
        Text(""),
        tbl,
        Text(""),
        Align.center(Text("💡 TYPE 'Q' OR CTRL+C TO EXIT", style="bold bright_yellow"))
    )

    return Panel(
        content,
        title="[bold bright_yellow]⚡ MAIN MENU ⚡[/bold bright_yellow]",
        border_style="bright_magenta",
        padding=(0, 1),
        width=BOX_WIDTH,
        expand=False
    )

# ============================================================
# 19. TASK MANAGER (OPTION 4)
# ============================================================
async def task_manager(state):
    task = load_task_state()
    if not task:
        console.print("[bold bright_yellow]📌 NO SAVED TASK FOUND.[/bold bright_yellow]")
        sline()
        return

    clear_screen()
    show_logo(fast=True)
    task_lines = capture_and_print(build_task_summary_renderable(task))
    task_lines += capture_and_print(f"[dim bright_cyan]{LINE}[/dim bright_cyan]")

    console.print("[bold bright_green]1.[/bold bright_green] [bright_white]▶ RESUME TASK[/bright_white]")
    console.print("[bold bright_green]2.[/bold bright_green] [bright_white]✎ UPDATE TASK[/bright_white]")
    console.print("[bold bright_green]3.[/bold bright_green] [bright_white]🗑 DELETE TASK[/bright_white]")
    console.print("[bold bright_green]4.[/bold bright_green] [bright_white]← BACK TO MENU[/bright_white]")
    sline()

    sub = stylish_input("SELECT (1-4)", color="bright_green")
    clear_last_lines(task_lines + 6)

    if sub == "1":
        await resume_task_from_file(state, task)

    elif sub == "2":
        console.print("[bold bright_yellow]⚡ UPDATE TASK DETAILS — PRESS ENTER TO KEEP CURRENT[/bold bright_yellow]")
        sline()

        u_target = stylish_input(f"TARGET [{task.get('target_name', '')}]", color="bright_green")
        if u_target:
            tn = format_phone_number(u_target)
            if len(tn) >= 10:
                task["target_name"] = tn
                task["target_jid"] = f"{tn}@s.whatsapp.net"
                console.print(f"[dim bright_cyan]📞 TARGET UPDATED: +{tn}[/dim bright_cyan]")

        u_header = stylish_input(f"HEADER [{task.get('header', '') or 'NONE'}]", color="bright_yellow")
        if u_header:
            task["header"] = u_header

        u_last = stylish_input(f"FOOTER [{task.get('last', '') or 'NONE'}]", color="bright_yellow")
        if u_last:
            task["last"] = u_last

        u_speed = stylish_input(f"SPEED [{task.get('speed', 1.0)}]", color="bright_yellow")
        if u_speed:
            try:
                s = float(u_speed)
                if s >= 0:
                    task["speed"] = s
            except Exception:
                pass

        # Update mention mode
        cur_mc = task.get("mention_cfg") or {}
        cur_m = "ALL" if cur_mc.get("mention_all") else (
            f"{len(cur_mc.get('numbers', []))} NUM" if cur_mc.get("numbers") else "NONE"
        )
        u_mention = stylish_input(f"UPDATE MENTION MODE? (Y/N) [{cur_m}]", color="bright_magenta")
        if u_mention.lower() == "y":
            task["mention_cfg"] = ask_mention_mode()

        cur_msg = os.path.basename(task.get("msg_file", "")) if task.get("msg_file") else "NONE"
        u_file = stylish_input(f"MSG FILE PATH [{cur_msg}] (ENTER=KEEP)", color="bright_cyan")
        if u_file:
            np = normalize_android_path(u_file)
            if os.path.isfile(np):
                task["msg_file"] = np
                task["line_idx"] = 0
                task["count"] = 0
                task["failed"] = 0
                console.print("[dim bright_cyan]📄 FILE UPDATED — PROGRESS RESET[/dim bright_cyan]")
            else:
                console.print("[bold bright_red]❌ FILE NOT FOUND — KEEPING OLD.[/bold bright_red]")

        save_task_state(task)
        console.print("[bold bright_green]✅ TASK UPDATED SUCCESSFULLY[/bold bright_green]")
        sline()

    elif sub == "3":
        confirm = stylish_input("CONFIRM DELETE? (Y/N)", color="bright_red")
        if confirm.lower() == "y":
            clear_task_state()
            console.print("[bold bright_green]✅ TASK DELETED[/bold bright_green]")
            sline()

    return

# ============================================================
# 20. MAIN MENU LOOP
# ============================================================
async def main_menu(state):
    while True:
        try:
            dline()
            menu_lines = capture_and_print(build_main_menu_renderable(state))
            sline()
            choice = stylish_input("SELECT OPTION (1-4)", color="bright_green").lower()
            clear_last_lines(menu_lines + 2)
        except (KeyboardInterrupt, EOFError):
            console.print("\n[bold bright_yellow]👋 EXITING...[/bold bright_yellow]")
            break
        except Exception:
            continue

        # ---------- OPTION 1 — PAIR ----------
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
                    console.print("[bold bright_green]✅ YOUR WHATSAPP CONNECT SUCCESSFUL[/bold bright_green]")
                    console.print(f"[bold bright_yellow]👤 WHATSAPP NAME:[/bold bright_yellow] [bold bright_cyan]{state.user_name}[/bold bright_cyan]")
                    dline()
                    await asyncio.sleep(1.2)
                    clear_screen()
                    show_logo(fast=True)
                else:
                    console.print("[bold bright_red]❌ PAIRING FAILED OR TIMED OUT.[/bold bright_red]")
                    sline()
            except Exception as e:
                console.print(f"[dim red]⚠ AUTO-SKIPPED ERROR: {e}[/dim red]")

        # ---------- OPTION 2 — SEND DIRECT (NO MENTIONS IN 1:1) ----------
        elif choice == "2":
            try:
                if not await auto_ensure_connected(state):
                    continue

                existing = load_task_state()
                if existing:
                    console.print("[bold bright_yellow]📌 PREVIOUS TASK DETECTED[/bold bright_yellow]")
                    console.print(f"[bright_cyan]TARGET:[/bright_cyan] {existing.get('target_name', '').upper()}  "
                                  f"[bright_cyan]SENT:[/bright_cyan] {existing.get('count', 0)}  "
                                  f"[bright_cyan]FAILED:[/bright_cyan] {existing.get('failed', 0)}")
                    sline()
                    resp = stylish_input("RESUME OLD TASK? (Y/N — N=START FRESH)", color="bright_yellow")
                    if resp.lower() == "y":
                        await resume_task_from_file(state, existing)
                        continue
                    else:
                        clear_task_state()
                        console.print("[dim bright_cyan]🗑 OLD TASK CLEARED — STARTING FRESH.[/dim bright_cyan]")
                        sline()

                target = ask_target_number()
                header = ask_header_name()
                payload = load_message_payload()
                speed = ask_speed()
                last = ask_last_name()
                jid = f"{target}@s.whatsapp.net"
                # Direct chats don't support mentions — pass None
                await send_payload_once(state.client, jid, target, header, payload, last, speed,
                                        mention_cfg=None, mode="DIRECT")
            except Exception as e:
                console.print(f"[dim red]⚠ AUTO-SKIPPED ERROR: {e}[/dim red]")

        # ---------- OPTION 3 — SEND GROUP (WITH MENTIONS) ----------
        elif choice == "3":
            try:
                if not await auto_ensure_connected(state):
                    continue

                existing = load_task_state()
                if existing and existing.get("mode") == "GROUP":
                    console.print("[bold bright_yellow]📌 PREVIOUS GROUP TASK DETECTED[/bold bright_yellow]")
                    console.print(f"[bright_cyan]GROUP:[/bright_cyan] {existing.get('target_name', '').upper()}  "
                                  f"[bright_cyan]SENT:[/bright_cyan] {existing.get('count', 0)}")
                    sline()
                    resp = stylish_input("RESUME OLD TASK? (Y/N — N=START FRESH)", color="bright_yellow")
                    if resp.lower() == "y":
                        await resume_task_from_file(state, existing)
                        continue
                    else:
                        clear_task_state()
                        console.print("[dim bright_cyan]🗑 OLD TASK CLEARED — STARTING FRESH.[/dim bright_cyan]")
                        sline()

                console.print("[bold bright_yellow]⏳ FETCHING ALL WHATSAPP GROUPS...[/bold bright_yellow]", soft_wrap=True)
                neon_spinner("LOADING GROUPS", 1.0)
                groups = await fetch_groups_smart(state.client, state.live_groups)
                if not groups:
                    console.print("[bold red]❌ NO GROUPS FOUND.[/bold red]")
                    sline()
                    continue

                rows = [(str(i), g["name"][:24], g["id"][:28]) for i, g in enumerate(groups, 1)]
                table_lines = capture_and_print(make_table(
                    "YOUR WHATSAPP GROUPS",
                    [("#", "dim"), ("GROUP NAME", "bright_cyan"), ("GROUP UID", "bright_green")],
                    rows))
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
                        table_lines = capture_and_print(make_table(
                            "YOUR WHATSAPP GROUPS",
                            [("#", "dim"), ("GROUP NAME", "bright_cyan"), ("GROUP UID", "bright_green")],
                            rows))
                        table_lines += capture_and_print(f"[dim bright_cyan]{LINE}[/dim bright_cyan]")

                if not selected:
                    continue

                console.print(f"[bold bright_green]✅ GROUP: {str(selected['name']).upper()}[/bold bright_green]")
                sline()

                # 🏷 MENTION MODE PROMPT
                mention_cfg = ask_mention_mode()

                header = ask_header_name()
                payload = load_message_payload()
                speed = ask_speed()
                last = ask_last_name()
                await send_payload_once(state.client, selected["id"], selected["name"], header, payload, last, speed,
                                        mention_cfg=mention_cfg, mode="GROUP")
            except Exception as e:
                console.print(f"[dim red]⚠ AUTO-SKIPPED ERROR: {e}[/dim red]")

        # ---------- OPTION 4 — TASK MANAGER ----------
        elif choice == "4":
            try:
                await task_manager(state)
            except Exception as e:
                console.print(f"[dim red]⚠ TASK MANAGER ERROR: {e}[/dim red]")

        # ---------- QUIT ----------
        elif choice == "q":
            console.print("[bold bright_yellow]👋 EXITING... GOODBYE NADEEM![/bold bright_yellow]")
            dline()
            break

        else:
            console.print("[bold bright_red]❌ INVALID OPTION. CHOOSE 1-4 (Q TO QUIT).[/bold bright_red]")
            sline()

# ============================================================
# 21. MAIN
# ============================================================
async def main():
    state = AppState()
    show_stylish_splash()
    loading_bar("INITIALIZING NADEEM ULTRA SYSTEM", 0.7)
    clear_screen()
    show_logo(fast=True)

    saved = load_task_state()
    if saved:
        console.print(f"[bold bright_yellow]📌 SAVED TASK FOUND — {saved.get('target_name', '?').upper()} "
                      f"(SENT={saved.get('count', 0)})[/bold bright_yellow]")
        console.print("[dim bright_cyan]USE MENU OPTION 4 TO RESUME OR UPDATE.[/dim bright_cyan]")
        sline()

    try:
        await main_menu(state)
    except KeyboardInterrupt:
        console.print("\n[bold bright_red]⏹ STOPPED BY USER.[/bold bright_red]")
    except Exception as e:
        console.print(f"[bold bright_red]❌ ERROR: {e}[/bold bright_red]")

if __name__ == "__main__":
    asyncio.run(main())
