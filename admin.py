#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NADEEM ADMIN APPROVAL MANAGER — v1.0
List / Add / Remove / Count approvals via GitHub Gist
"""
import json, os, re, sys, time, urllib.request, urllib.error

# ============================================================
# CONFIG — यहाँ अपना PAT और Gist ID भरें
# ============================================================
GITHUB_TOKEN = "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"
GIST_ID = "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
GIST_FILENAME = "approved_keys.json"
API_BASE = f"https://api.github.com/gists/{GIST_ID}"

def c_b(s): return f"\033[1m{s}\033[0m"
def c_c(s): return f"\033[96m{s}\033[0m"
def c_g(s): return f"\033[92m{s}\033[0m"
def c_r(s): return f"\033[91m{s}\033[0m"
def c_y(s): return f"\033[93m{s}\033[0m"
def c_m(s): return f"\033[95m{s}\033[0m"
def clear(): os.system("clear" if os.name == "posix" else "cls")

def gh(url, method="GET", data=None):
    headers = {"Authorization": f"token {GITHUB_TOKEN}",
               "Accept": "application/vnd.github.v3+json",
               "Content-Type": "application/json",
               "User-Agent": "Nadeem-Admin/1.0"}
    body = json.dumps(data).encode("utf-8") if data else None
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))

def fetch_approved():
    try:
        gist = gh(API_BASE)
        content = gist.get("files", {}).get(GIST_FILENAME, {}).get("content", "")
        if not content: return []
        data = json.loads(content)
        return data.get("approved", []) if isinstance(data, dict) else (data if isinstance(data, list) else [])
    except urllib.error.HTTPError as e:
        print(c_r(f"❌ GitHub Error: {e.code} {e.reason}")); return []
    except Exception as e:
        print(c_r(f"❌ Error: {e}")); return []

def save_approved(lst):
    payload = {"files": {GIST_FILENAME: {"content": json.dumps({"approved": lst}, indent=2, ensure_ascii=False)}}}
    try:
        gh(API_BASE, method="PATCH", data=payload); return True
    except urllib.error.HTTPError as e:
        print(c_r(f"❌ Save Failed: {e.code} {e.reason}")); return False
    except Exception as e:
        print(c_r(f"❌ Save Failed: {e}")); return False

def e_code(e): return str(e.get("code","")).strip() if isinstance(e,dict) else str(e).strip()
def e_name(e): return (e.get("name") or e.get("user") or "Unknown") if isinstance(e,dict) else "Legacy"
def e_device(e): return (e.get("device") or "-") if isinstance(e,dict) else "-"
def e_date(e):
    if isinstance(e, dict):
        if e.get("approved_date"): return e["approved_date"]
        ts = e.get("approved_at")
        if ts: return time.strftime("%Y-%m-%d %H:%M", time.localtime(int(ts)))
    return "-"

def cmd_list():
    clear()
    print(c_m("═" * 70)); print(c_b(c_c("  📋 ALL APPROVED USERS"))); print(c_m("═" * 70))
    approved = fetch_approved()
    if not approved: print(c_y("⚠ कोई यूज़र अप्रूव्ड नहीं है।")); return
    print(c_g(f"✅ कुल अप्रूव्ड: {len(approved)}")); print()
    print(c_b(f"{'#':<4}{'CODE':<18}{'NAME':<18}{'DEVICE':<18}{'DATE':<16}"))
    print("-" * 74)
    for i, e in enumerate(approved, 1):
        print(f"{i:<4}{e_code(e):<18}{e_name(e)[:16]:<18}{e_device(e)[:16]:<18}{e_date(e):<16}")

def cmd_add():
    clear()
    print(c_m("═" * 70)); print(c_b(c_c("  ➕ ADD NEW APPROVAL"))); print(c_m("═" * 70))
    print(c_y("👉 WhatsApp पर आया पूरा मैसेज पेस्ट करें:"))
    raw = input("> ").strip()
    if not raw: return
    m = re.search(r"\b(\d{15})\b", raw)
    if not m: print(c_r("❌ 15-digit code नहीं मिला।")); return
    code = m.group(1)
    device = "Unknown"
    dm = re.search(r"DEVICE\s*[:\-]\s*([^|\n\r]+)", raw, re.IGNORECASE)
    if dm: device = dm.group(1).strip()
    name = input(c_c("User Name (जैसा WhatsApp पर दिखा): ")).strip() or "Unknown"
    if device == "Unknown":
        d_in = input(c_c("Device (optional): ")).strip()
        if d_in: device = d_in
    approved = fetch_approved()
    if any(e_code(e) == code for e in approved):
        print(c_r(f"❌ {code} पहले से approved है।")); return
    approved.append({"code": code, "name": name, "device": device,
                     "approved_at": int(time.time()),
                     "approved_date": time.strftime("%Y-%m-%d %H:%M:%S")})
    if save_approved(approved):
        print(c_g(f"✅ APPROVED: {name} — {code} ({device})"))
        print(c_y(f"📌 कुल अब: {len(approved)}"))
    else: print(c_r("❌ SAVE FAILED"))

def cmd_remove():
    clear()
    print(c_m("═" * 70)); print(c_b(c_c("  🗑 REMOVE APPROVAL"))); print(c_m("═" * 70))
    approved = fetch_approved()
    if not approved: print(c_y("कोई यूज़र नहीं।")); return
    print(c_g(f"कुल: {len(approved)}")); print()
    for i, e in enumerate(approved, 1):
        print(f"  {i}. {c_c(e_code(e))}  {c_b(e_name(e))}  [{e_device(e)}]")
    print()
    choice = input(c_c("किसे हटाएँ? (# या 15-digit code): ")).strip()
    if not choice: return
    target = None
    if choice.isdigit() and len(choice) < 15:
        idx = int(choice) - 1
        if 0 <= idx < len(approved): target = e_code(approved[idx])
    else:
        target = choice
    if not target: print(c_r("❌ INVALID")); return
    new_list = [e for e in approved if e_code(e) != target]
    if len(new_list) == len(approved):
        print(c_r(f"❌ {target} नहीं मिला।")); return
    if save_approved(new_list):
        print(c_g(f"✅ REMOVED: {target}"))
        print(c_y(f"📌 कुल अब: {len(new_list)}"))
        print(c_r("⚠ यूज़र का टूल अगले स्टार्ट पर लॉक हो जाएगा।"))
    else: print(c_r("❌ SAVE FAILED"))

def cmd_count():
    approved = fetch_approved()
    print(); print(c_g(f"📊 कुल अप्रूव्ड यूज़र: {len(approved)}"))
    if approved:
        print()
        for e in approved[:5]: print(f"  • {e_name(e)} — {e_code(e)}")
        if len(approved) > 5: print(c_y(f"  ... और {len(approved)-5}"))

def main():
    if "ghp_XXX" in GITHUB_TOKEN or "xxxxxxx" in GIST_ID.lower():
        print(c_r("❌ पहले GITHUB_TOKEN और GIST_ID भरें!"))
        print(c_y("\nसेटअप:")); print("  1. github.com → Settings → Developer settings → Tokens (classic)")
        print("  2. Scope: 'gist' tick → token copy")
        print("  3. gist.github.com → New secret gist → File: approved_keys.json → {\"approved\":[]}")
        print("  4. Gist URL से GIST_ID लें"); return
    while True:
        clear()
        print(c_m("═" * 70)); print(c_b(c_c("  🔐 NADEEM ADMIN — APPROVAL MANAGER v1.0"))); print(c_m("═" * 70))
        print(f"  Gist ID: {c_y(GIST_ID[:15])}..."); print()
        print(f"  {c_b('1.')} 📋 List All       (सभी यूज़र + नाम + तारीख)")
        print(f"  {c_b('2.')} ➕ Add New         (WhatsApp मैसेज पेस्ट)")
        print(f"  {c_b('3.')} 🗑 Remove          (किसी को हटाएँ)")
        print(f"  {c_b('4.')} 📊 Count           (कुल अप्रूव्ड)")
        print(f"  {c_b('Q.')} 👋 Exit"); print()
        choice = input(c_c("SELECT (1-4, Q): ")).strip().lower()
        if choice == "1": cmd_list()
        elif choice == "2": cmd_add()
        elif choice == "3": cmd_remove()
        elif choice == "4": cmd_count()
        elif choice == "q": break
        else: print(c_r("❌ Invalid"))
        if choice != "q": input("\n" + c_y("Enter दबाएँ..."))

if __name__ == "__main__":
    try: main()
    except KeyboardInterrupt: print("\n👋 Bye")
