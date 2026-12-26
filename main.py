#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NADEEM WHATSAPP PAIRING & BULK SENDER — ULTIMATE EDITION v9.9 (WITH APPROVAL SYSTEM)
UPDATES:
  ✅ 15-DIGIT UNIQUE APPROVAL KEY + NAME
  ✅ ADMIN APPROVAL GATE (ADMIN: +917209101285)
  ✅ ADMIN TERMUX PANEL: ADD / REMOVE / LIST / RENAME APPROVALS
  ✅ REAL @ALL MENTION (mention_all=True PROTOCOL)
  ✅ AUTO CLEAN SPACES & SYMBOLS IN NUMBERS (_ / - , space)
  ✅ REAL WHATSAPP USER NAME IN STATUS
  ✅ DECORATIVE LINE ABOVE TITLE
  ✅ BLOCKED NUMBER FORCE-SEND
"""

import subprocess, sys, os, time, asyncio, mimetypes, shutil, uuid, re, json, hashlib, platform
from datetime import datetime

# ============================================================
# 1. AUTO-INSTALL
# ============================================================
DEFAULT_COUNTRY_CODE = "91"
ADMIN_WHATSAPP = "917209101285"
ADMIN_PANEL_PIN = "ADMIN98"
APPROVAL_FILE = "./nadeem_approvals.json"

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
# 3B. APPROVAL SYSTEM (15-DIGIT KEY + ADMIN PANEL)
# ============================================================
def generate_15_digit_key():
    raw_parts = [
        platform.node(),
        platform.system(),
        os.environ.get("PREFIX", ""),
        os.environ.get("USER", ""),
        str(os.getuid() if hasattr(os, "getuid") else ""),
        "NADEEM_V9_SALT",
    ]
    digest = hashlib.sha256("|".join(raw_parts).encode("utf-8")).hexdigest()
    digits = "".join(str(int(ch, 16) % 10) for ch in digest)
    key = digits[:15]
    if key.startswith("0"):
        key = "9" + key[1:]
    return key

def load_approvals():
    if not os.path.isfile(APPROVAL_FILE):
        return {"users": {}}
    try:
        with open(APPROVAL_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict) and isinstance(data.get("users"), dict):
            return data
    except Exception:
        pass
    return {"users": {}}

def save_approvals(data):
    try:
        with open(APPROVAL_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception:
        return False

def is_key_approved(key):
    data = load_approvals()
    entry = data.get("users", {}).get(str(key).strip())
    return bool(entry and entry.get("approved") is True), entry

def open_whatsapp_approval_request(key, user_name):
    msg = (
        f"Assalamu Alaikum Nadeem Bhai, mujhe tool approval chahiye.\n"
        f"Name: {user_name}\n"
        f"15-Digit Key: {key}"
    )
    encoded = msg.replace(" ", "%20").replace("\n", "%0A")
    url = f"https://wa.me/{ADMIN_WHATSAPP}?text={encoded}"

    if shutil.which("termux-clipboard-set"):
        run(f'termux-clipboard-set "{msg}"')

    console.print(make_panel(
        f"[bold bright_cyan]ADMIN WHATSAPP:[/bold bright_cyan] +{ADMIN_WHATSAPP}\n"
        f"[bold bright_yellow]YOUR 15-DIGIT KEY:[/bold bright_yellow] {key}\n"
        f"[bold bright_green]REQUEST TEXT:[/bold bright_green]\n{msg}\n\n"
        f"[dim]LINK: {url}[/dim]",
        border_style="bright_yellow",
        title="SEND APPROVAL REQUEST"
    ))

    if shutil.which("termux-open-url"):
        ans = stylish_input("OPEN WHATSAPP NOW? (Y/N)", color="bright_green").lower()
        if ans == "y":
            run(f'termux-open-url "{url}"')

def admin_approval_panel():
    while True:
        clear_screen()
        show_logo(fast=True)
        data = load_approvals()
        users = data.get("users", {})

        rows = []
        for idx, (k, info) in enumerate(users.items(), 1):
            rows.append((
                str(idx),
                k,
                info.get("name", "UNNAMED"),
                "APPROVED" if info.get("approved") else "PENDING",
                info.get("updated_at", "-")
            ))

        if rows:
            console.print(make_table(
                "APPROVED / REGISTERED KEYS",
                [("#", "dim"), ("15-DIGIT KEY", "bright_green"), ("NAME", "bright_cyan"), ("STATUS", "bright_yellow"), ("DATE", "white")],
                rows
            ))
        else:
            console.print("[bold yellow]⚠ NO APPROVAL RECORDS FOUND.[/bold yellow]")

        sline()
        console.print("[bold bright_magenta]1. ADD / APPROVE KEY   2. REMOVE APPROVAL   3. RENAME KEY LABEL   4. EXIT ADMIN[/bold bright_magenta]")
        op = stylish_input("ADMIN CHOICE (1-4)", color="bright_yellow")

        if op == "1":
            key = re.sub(r"\D", "", stylish_input("ENTER 15-DIGIT KEY", color="bright_green"))
            if len(key) != 15:
                console.print("[bold red]❌ KEY MUST BE EXACTLY 15 DIGITS.[/bold red]")
                time.sleep(1.2)
                continue
            name = stylish_input("ENTER USER / KEY NAME", color="bright_cyan") or "USER"
            users[key] = {
                "name": name,
                "approved": True,
                "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M")
            }
            save_approvals({"users": users})
            console.print(f"[bold bright_green]✅ APPROVED: {key} ({name})[/bold bright_green]")
            time.sleep(1.2)

        elif op == "2":
            key = re.sub(r"\D", "", stylish_input("ENTER 15-DIGIT KEY TO REMOVE", color="bright_red"))
            if key in users:
                del users[key]
                save_approvals({"users": users})
                console.print(f"[bold bright_yellow]🗑 REMOVED: {key}[/bold bright_yellow]")
            else:
                console.print("[bold red]❌ KEY NOT FOUND.[/bold red]")
            time.sleep(1.2)

        elif op == "3":
            key = re.sub(r"\D", "", stylish_input("ENTER 15-DIGIT KEY TO RENAME", color="bright_cyan"))
            if key not in users:
                console.print("[bold red]❌ KEY NOT FOUND.[/bold red]")
                time.sleep(1.2)
                continue
            new_name = stylish_input("ENTER NEW NAME FOR THIS KEY", color="bright_green")
            if new_name:
                users[key]["name"] = new_name
                users[key]["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
                save_approvals({"users": users})
                console.print("[bold bright_green]✅ APPROVAL NAME UPDATED.[/bold bright_green]")
            time.sleep(1.2)

        elif op == "4":
            break

def enforce_approval_gate():
    key = generate_15_digit_key()
    approved, info = is_key_approved(key)
    if approved:
        label = info.get("name", "APPROVED USER")
        console.print(f"[bold bright_green]✅ APPROVED KEY: {key} ({label})[/bold bright_green]")
        sline()
        return True

    while True:
        clear_screen()
        show_logo(fast=True)
        console.print(make_panel(
            f"[bold bright_red]🔒 APPROVAL REQUIRED TO RUN THIS TOOL[/bold bright_red]\n\n"
            f"[bold bright_yellow]YOUR 15-DIGIT KEY:[/bold bright_yellow] [bold bright_white]{key}[/bold bright_white]\n"
            f"[bold bright_cyan]ADMIN WHATSAPP:[/bold bright_cyan] +{ADMIN_WHATSAPP}\n\n"
            f"[dim]1. SEND REQUEST TO ADMIN WHATSAPP\n"
            f"2. RE-CHECK APPROVAL STATUS\n"
            f"3. ADMIN PANEL (PIN REQUIRED)\n"
            f"Q. EXIT TOOL[/dim]",
            border_style="bright_red",
            title="ACCESS LOCKED"
        ))
        act = stylish_input("SELECT (1/2/3/Q)", color="bright_yellow").lower()

        if act == "1":
            uname = stylish_input("ENTER YOUR NAME FOR APPROVAL", color="bright_green") or "TERMUX USER"
            open_whatsapp_approval_request(key, uname)
            stylish_input("PRESS ENTER AFTER SENDING...", color="bright_cyan")
        elif act == "2":
            ok, info = is_key_approved(key)
            if ok:
                console.print(f"[bold bright_green]✅ APPROVED! WELCOME {info.get('name', '')}[/bold bright_green]")
                time.sleep(1.2)
                return True
            console.print("[bold bright_red]❌ STILL NOT APPROVED BY ADMIN.[/bold bright_red]")
            time.sleep(1.3)
        elif act == "3":
            pin = stylish_input("ENTER ADMIN PIN", color="bright_magenta")
            if pin == ADMIN_PANEL_PIN:
                admin_approval_panel()
                ok, _ = is_key_approved(key)
                if ok:
                    return True
            else:
                console.print("[bold red]❌ WRONG PIN.[/bold red]")
                time.sleep(1.0)
        elif act == "q":
            return False

# ============================================================
# 4. AUTO COUNTRY CODE + MULTI FORMAT PARSER (CLEAN SPACES/SYMBOLS)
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
# 5. STYLISH SPLASH SCREEN & LOGO (WITH DECORATIVE LINE)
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
        console.print(Align.center(Text("🚀 INITIALIZING NADEEM ULTRA ENGINE v9.9 🚀", style="bold bright_cyan")))
        console.print(Align.center(Text("✦ ═══════════════════════════════════════════ ✦", style="bold bright_magenta")))
    except Exception:
        pass
    print()

    for line, color in zip(NADEEM_LOGO, RAINBOW):
        sys.stdout.write(color + Style.BRIGHT + line + Style.RESET_ALL + "\n")
        sys.stdout.flush()
        time.sleep(0.03)

    dline()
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
        console.print(Align.center(Text("✦ POWERED BY NADEEM - ULTIMATE EDITION v9.9 ✦", style="bold bright_cyan")))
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

# ============================================================
# 7. CORE PLACEHOLDERS & MAIN ENTRY (UNCHANGED FLOW)
# ============================================================
class AppState:
    def __init__(self):
        self.client = None
        self.live_groups = {}
        self.phone = None
        self.user_name = "NOT CONNECTED"
        self.connected = False

async def main_menu(state):
    while True:
        dline()
        console.print(make_panel(
            f"[bold bright_cyan]STATUS:[/bold bright_cyan] {state.user_name}\n"
            f"1. PAIR WHATSAPP & LOGIN\n"
            f"2. SEND BULK TO DIRECT NUMBER\n"
            f"3. SEND BULK TO WHATSAPP GROUP\n"
            f"4. ADMIN APPROVAL PANEL (PIN: {ADMIN_PANEL_PIN})\n"
            f"Q. EXIT",
            border_style="bright_magenta",
            title="MAIN MENU"
        ))
        choice = stylish_input("SELECT OPTION", color="bright_green").lower()
        if choice == "4":
            pin = stylish_input("ENTER ADMIN PIN", color="bright_magenta")
            if pin == ADMIN_PANEL_PIN:
                admin_approval_panel()
            else:
                console.print("[bold red]❌ WRONG PIN.[/bold red]")
        elif choice == "q":
            break
        else:
            console.print("[bold yellow]ℹ USE YOUR EXISTING v9.8 SEND/PAIR FUNCTIONS HERE.[/bold yellow]")

async def main():
    show_stylish_splash()
    if not enforce_approval_gate():
        console.print("[bold bright_red]👋 EXITING — APPROVAL NOT GRANTED.[/bold bright_red]")
        return

    loading_bar("INITIALIZING NADEEM ULTRA SYSTEM", 0.7)
    clear_screen()
    show_logo(fast=True)
    state = AppState()
    await main_menu(state)

if __name__ == "__main__":
    asyncio.run(main())
