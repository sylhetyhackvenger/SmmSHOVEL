![Banner 1](assets/file_0000000059348207b050f7557cca6789.png)
<div align="center">

# SmmSHOVEL

### SMM Panel — SOCIAL MEDIA SERVICING ENGINE

**Termux Terminal-native SMM control surface for Termux and beyond.**

[![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Termux%20%7C%20Linux%20%7C%20Windows%20%7C%20macOS-4B8BBE?style=for-the-badge)](https://termux.dev)
[![Status](https://img.shields.io/badge/Status-Active-brightgreen?style=for-the-badge)]()
[![Author](https://img.shields.io/badge/Author-SYLHETYHACKVENGER%20(THE--ERROR808)-red?style=for-the-badge)](https://github.com/)

**Instagram · Facebook · TikTok · YouTube**

`Views` · `Likes` · `Comments` · `Followers` · `Subscribers` · `Shares`

---

*Built for operators. Designed for terminals. Engineered for speed.*

</div>

---

## Table of Contents

- [Introduction](#introduction)
- [Philosophy](#philosophy)
- [Feature Matrix](#feature-matrix)
- [Architecture Overview](#architecture-overview)
- [System Requirements](#system-requirements)
- [Installation](#installation)
  - [Termux Installation](#termux-installation)
  - [Linux Installation](#linux-installation)
  - [Windows Installation](#windows-installation)
  - [macOS Installation](#macos-installation)
- [Quick Start](#quick-start)
- [First-Run Setup](#first-run-setup)
- [Configuration](#configuration)
- [Environment Variables](#environment-variables)
- [Usage Guide](#usage-guide)
  - [Creating Orders](#creating-orders)
  - [Live Progress Monitoring](#live-progress-monitoring)
  - [Order History](#order-history)
  - [Order Detail & Actions](#order-detail--actions)
  - [Provider Status](#provider-status)
  - [Credential Management](#credential-management)
  - [CSV Export](#csv-export)
- [Provider Compatibility](#provider-compatibility)
- [Free Service Discovery](#free-service-discovery)
- [Error Handling](#error-handling)
  - [Not Enough Funds](#not-enough-funds)
  - [Network Failures](#network-failures)
  - [Provider Rejections](#provider-rejections)
- [Database Schema](#database-schema)
- [Security Model](#security-model)
- [Threat Model](#threat-model)
- [Operational Security](#operational-security)
- [Performance Tuning](#performance-tuning)
- [Troubleshooting](#troubleshooting)
- [FAQ](#faq)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [Code of Conduct](#code-of-conduct)
- [Legal Disclaimer](#legal-disclaimer)
- [Credits](#credits)
- [License](#license)

---

## Introduction

**SmmSHOVEL** is a single-file, terminal-native control surface for any
SMM (Social Media Marketing) panel that speaks the **SMM API v2** protocol.
It abstracts away the raw HTTP plumbing behind a clean, color-coded,
progress-driven interface — turning what is normally a scatter of `curl`
invocations into a structured operator workflow.

The tool was built from a simple observation: most SMM panels expose the
same API, yet the tooling around them remains brittle, one-off, and
unfriendly to mobile terminals. SmmSHOVEL unifies that experience:

- **One file.** No build step, no virtualenv gymnastics, no compiled deps.
- **One database.** Local SQLite keeps every order, every log, every
  provider response.
- **One workflow.** Platform → service → target → quantity → confirm →
  watch. Every step is guided and validated.
- **One source of truth.** Credentials, balance, and free-service counts
  are surfaced up front, so you never fire an order against an empty
  wallet by accident.

It runs identically inside **Termux** on Android, a Linux server over SSH,
a Windows console, or a macOS terminal — with proper ANSI handling on
each platform.

---

## Philosophy

SmmSHOVEL is built on four principles:

### 1. Operator-first, not developer-first

Every prompt, error, and panel is written for the person *running* the
order, not the person *reading the source*. Errors explain **what happened**,
**why**, and **what to do next** — not just `KeyError: 'order'`.

### 2. Free-first, paid-second

The tool does not hide the economics. When you create an order it:

1. Tries to find a **FREE** service (rate = 0) at your provider.
2. Falls back to the cheapest **PAID** service only if no free one exists.
3. Warns you *before* dispatch if your balance cannot cover the estimate.

This makes SmmSHOVEL particularly useful against panels that offer a
genuine free tier for testing.

### 3. Observable by default

Every provider interaction — dispatch, poll, cancel, error — is recorded
to the local database with a timestamp and severity. Nothing is lost when
a poll fails, a network drops, or a user Ctrl-C's mid-flight.

### 4. Stateless where it matters, stateful where it counts

Credentials live on disk. Orders live in SQLite. Progress is **detachable**:
pressing `Ctrl-C` during live monitoring does *not* cancel the order at the
provider — it simply detaches your terminal, and you can reattach at any
time from the order detail screen.

---

## Feature Matrix

| Capability | Status | Notes |
|---|---|---|
| Multi-platform support | ✅ | Instagram, Facebook, TikTok, YouTube |
| Multi-service support | ✅ | Views, likes, comments, followers, subscribers, shares |
| Any SMM API v2 provider | ✅ | SMMStone, JAP, PeakSMM, custom panels |
| Free-service auto-selection | ✅ | Rate = 0 services preferred |
| Paid-service fallback | ✅ | Cheapest match used if no free service |
| Live progress bar | ✅ | Real delivery from provider `remains` field |
| ETA + delivery rate | ✅ | Smoothed exponential average |
| Detachable orders | ✅ | Ctrl-C does not cancel at provider |
| Local SQLite persistence | ✅ | Orders, logs, provider responses |
| CSV export | ✅ | Full order history |
| Credential vaulting | ✅ | Owner-only file permissions |
| Balance pre-flight check | ✅ | Warns before underspend rejection |
| Short-link expansion | ✅ | `vt.tiktok.com`, `youtu.be`, `fb.watch` |
| Retry-safe HTTP layer | ✅ | 3 attempts, backoff, 5xx retried |
| Free-service counter | ✅ | Per-platform count in status panel |
| ANSI on Windows | ✅ | Console mode enabled at startup |
| Termux-tuned colors | ✅ | Detects `TERMUX_VERSION` |
| No external deps | ✅ | Only `requests` |
| No build step | ✅ | Single `.py` file |

---

## Architecture Overview

SmmSHOVEL is deliberately structured as a **flat, layered monolith** —
one file, but internally organized into clear concerns:

```

┌─────────────────────────────────────────────────────────────┐
│                        PRESENTATION                         │
│  banner()  panel()  heading()  orders_table()  kv()  fit()  │
│  ask_choice()  ask_text()  ask_int()  confirm()             │
└─────────────────────────────┬───────────────────────────────┘
│
┌─────────────────────────────▼───────────────────────────────┐
│                        WORKFLOWS                            │
│  interactive_order()  watch_order()  view_orders()          │
│  view_order_detail()  show_provider_status()  show_help()   │
└─────────────────────────────┬───────────────────────────────┘
│
┌─────────────────────────────▼───────────────────────────────┐
│                        DOMAIN                               │
│  SMMProvider  find_service()  dispatch_order()              │
│  normalise_url()  platform_counts()  _rate_of()             │
└─────────────────────────────┬───────────────────────────────┘
│
┌─────────────────────────────▼───────────────────────────────┐
│                     PERSISTENCE                             │
│  db()  init_db()  db_insert_order()  db_update()  db_log()  │
│  db_show_orders()  db_logs()  db_export_csv()               │
└─────────────────────────────┬───────────────────────────────┘
│
┌─────────────────────────────▼───────────────────────────────┐
│                       RUNTIME                               │
│  CONFIG  now_iso()  fmt_secs()  money()  ANSI helpers       │
└─────────────────────────────────────────────────────────────┘

```

### Data flow for a single order

```

User input
│
▼
find_service()           ← matches platform + service keywords
│                      among provider services, prefers rate=0
▼
dispatch_order()         ← normalises short links, enforces min/max
│
▼
SMMProvider.add_order()  ← POST action=add
│
▼
db_update(status=processing, provider_id=...)
│
▼
watch_order()            ← polls action=status every 10 s
│                      writes delivered count to DB on every tick
▼
db_update(status=completed | failed)

```

---

## System Requirements

| Component | Minimum | Recommended |
|---|---|---|
| Python | 3.8 | 3.11+ |
| RAM | 64 MB | 256 MB |
| Disk | 2 MB | 10 MB |
| Network | Any HTTP(S) | Low-latency to provider |
| Terminal | ANSI-capable | 80×24 or larger |
| OS | Termux, Linux, Windows 10, macOS 11 | Any modern OS |

The only third-party dependency is **`requests`**.

---

## Installation

### Termux Installation

```bash
pkg update && pkg upgrade -y
pkg install python git -y
pip install requests
git clone https://github.com/your-org/smmshovel.git
cd smmshovel
python main.py
```

SmmSHOVEL detects TERMUX_VERSION and forces color output — no extra
configuration needed.

Linux Installation

```bash
sudo apt update && sudo apt install -y python3 python3-pip git
pip3 install --user requests
git clone https://github.com/your-org/smmshovel.git
cd smmshovel
python3 main.py
```

Windows Installation

```powershell
winget install Python.Python.3.11
py -m pip install requests
git clone https://github.com/your-org/smmshovel.git
cd smmshovel
py main.py
```

Windows console mode is enabled via SetConsoleMode(-11, 7) at startup,
so ANSI colors work even in legacy cmd.exe.

macOS Installation

```bash
brew install python git
pip3 install requests
git clone https://github.com/your-org/smmshovel.git
cd smmshovel
python3 main.py
```

---

Quick Start

```bash
# 1. Clone and install
git clone https://github.com/your-org/smmshovel.git
cd smmshovel
pip install requests

# 2. Run
python main.py

# 3. Follow the first-run wizard:
#    - Paste your provider API key
#    - Press Enter to accept the default URL (or paste your own)
#    - Confirm the services list was fetched

# 4. From the main menu, press 1 to create your first order.
```

---

First-Run Setup

On first run, SmmSHOVEL walks you through a three-step setup:

Step 1 — Provider API key. Found on your panel's API page. Input is
not echoed to the terminal history.

Step 2 — Provider API URL. Press Enter to accept the default
(https://smmstone.com/api/v2) or paste your own. URL must begin with
http:// or https://.

Step 3 — Verification. SmmSHOVEL performs a services request against
the provider to confirm the key and URL are valid. If verification fails
you are asked whether to save anyway — useful for panels that are
temporarily down.

Credentials are stored at:

```
~/.smm_shovel.json
```

with owner-only permissions (chmod 0600), and a saved_at ISO-8601
timestamp for audit purposes.

---

Configuration

Environment Variables

Variable Default Purpose
SMM_CONFIG ~/.smm_shovel.json Credential file location
SMM_DB smm_shovel.db SQLite database path
SMM_CSV orders.csv CSV export path
NO_COLOR unset Force-disable ANSI colors

Example:

```bash
export SMM_CONFIG=/etc/smmshovel/creds.json
export SMM_DB=/var/lib/smmshovel/orders.db
export SMM_CSV=/var/log/smmshovel/export.csv
python main.py
```

Runtime Constants

These are defined in the CONFIG dictionary at the top of the file:

Key Default Meaning
POLL_SECS 10 Seconds between status polls
HTTP_TIMEOUT 25 Per-request timeout
HTTP_RETRIES 3 Retry attempts for 5xx / network errors

---

Usage Guide

Creating Orders

Menu item 1 opens the order creation flow:

1. Platform — Instagram, Facebook, TikTok, or YouTube.
2. Service — views, likes, comments, followers, subscribers, or shares
   (the exact list depends on the platform).
3. Target — a post/reel/video URL, or an account/channel URL for
   followers and subscribers.
4. Quantity — integer between 1 and 100,000 (provider limits enforced
   at dispatch time).

Before confirmation, SmmSHOVEL shows an order summary with:

· Provider service name and rate.
· FREE or PAID tag.
· Min/max quantity.
· Estimated cost and current balance.
· A warning if balance is insufficient.

Live Progress Monitoring

Once the provider accepts the order, SmmSHOVEL enters live monitoring:

```
  ⠋ Order #42  →  provider #90210   PROCESSING
  [██████████████░░░░░░░░░░░░░░░░]  41.7%
  done 1250/3000   rate 4.83/s   eta 6m02s
```

Press Ctrl-C to detach. The order continues running at the
provider — you can reattach from the order detail screen (menu 3).
This is intentional: Ctrl-C should never cancel a live paid order.

Order History

Menu item 2 shows the 30 most recent orders in a bordered table
with per-row target URL rendering, status coloring, and delivered counts.

Order Detail & Actions

Menu item 3 opens a full detail view with:

· Every database column for the order.
· A chronological log with timestamps and severity levels
  (info, warn, error).
· Watch live — reattach to live monitoring.
· Cancel order — send action=cancel to the provider.
· Show raw provider status — dump the raw JSON response.

Provider Status

Menu item 4 shows:

· Endpoint URL.
· Masked API key.
· Balance (with currency symbol).
· Service count, split per platform into total and free (rate = 0).

This panel is also shown at startup as a connection check.

Credential Management

Menu item 5 re-runs the setup wizard. Existing credentials are
preserved unless you confirm overwrite.

CSV Export

Menu item 6 writes the entire order history to orders.csv
(configurable via SMM_CSV). The export includes every column in the
orders table.

---

Provider Compatibility

SmmSHOVEL targets the SMM API v2 protocol, which is spoken by
essentially every modern panel. Tested against:

· SMMStone — https://smmstone.com/api/v2
· JAP — https://justanotherpanel.com/api/v2
· PeakSMM — https://peaksmm.com/api/v2
· Custom panels — any endpoint that returns action=services,
  action=add, action=status, action=balance, action=cancel.

Required provider capabilities

Action Required? Used for
services ✅ Service discovery
add ✅ Order dispatch
status ✅ Live monitoring
balance ⚠️ Optional Cost pre-flight warning
cancel ⚠️ Optional Manual cancellation

If a provider does not expose balance, SmmSHOVEL degrades gracefully
and shows n/a in the status panel.

---

Free Service Discovery

One of SmmSHOVEL's most distinctive behaviors: when you create an order,
it prefers free services at the provider.

How it works

1. All services are fetched once per session.
2. For each (platform, service) pair, services are filtered by keyword
   match on the name field.
3. Services whose name contains refill or guarantee are excluded.
4. If any remaining service has rate == 0, it is selected.
5. Otherwise, the service with the lowest rate is selected.

Why this matters

Many panels offer a small free tier per platform — a few hundred views,
a handful of likes — intended for testing. SmmSHOVEL surfaces this
automatically instead of forcing you to scroll through 200 service
names to find them.

The provider status panel shows exactly how many free services exist
per platform:

```
Platform            Total    Free
Instagram              41      12
Facebook               38       7
TikTok                 52      19
YouTube                27       4
```

---

Error Handling

Not Enough Funds

This is the single most common provider error. It means your provider
account has insufficient credit — not that SmmSHOVEL has failed.

SmmSHOVEL translates the raw provider response into actionable guidance:

```
✘ Order failed

  Provider rejected the order: not enough funds
  › Your provider account is out of credit.
  › Add funds on the provider panel, or pick a FREE service (rate = 0).
  › Menu 4 shows how many services are truly free.
```

The exact error is also written to the order's log and can be inspected
from menu 3.

Network Failures

Network failures are retried up to HTTP_RETRIES times with linear
backoff (1.5 s, 3 s, 4.5 s). 5xx responses are treated as transient;
4xx responses are treated as terminal.

If a poll fails (during live monitoring), the failure is logged and the
poll loop simply continues — the order remains live at the provider.

Provider Rejections

Any provider error that is not balance-related is surfaced verbatim:

```
✘ Order failed

  add order failed: service is currently unavailable
```

Nothing is swallowed. Nothing is fabricated.

---

Database Schema

SmmSHOVEL uses a single SQLite file with two tables.

orders

Column Type Notes
id INTEGER PK Local order ID
platform TEXT instagram / facebook / tiktok / youtube
service TEXT views / likes / …
target_url TEXT Post or account URL
account_url TEXT Optional source account URL
quantity INTEGER Requested quantity
delivered INTEGER Delivered quantity (updated live)
status TEXT pending / processing / completed / failed
attempts INTEGER Reserved for retry logic
provider_id TEXT Provider-side order ID
provider_service TEXT Provider-side service ID
provider_charge REAL Charged amount
error TEXT Last error message
created_at TEXT ISO-8601 UTC
updated_at TEXT ISO-8601 UTC

logs

Column Type Notes
id INTEGER PK 
order_id INTEGER FK to orders.id
level TEXT info / warn / error
message TEXT 
created_at TEXT ISO-8601 UTC

Schema migrations are performed automatically on startup via
_migrate() — new columns are added with ALTER TABLE … ADD COLUMN
if they are missing from an older database.

---

Security Model

SmmSHOVEL takes a conservative, minimal-footprint approach to
security.

Credential storage

· Stored in a single JSON file at ~/.smm_shovel.json by default.
· File permissions are set to 0600 (S_IRUSR | S_IWUSR) at write
  time.
· The API key is never printed in full in any panel — it is masked
  to abcd••••••••wxyz in show_provider_status() and
  status_panel().

Network behavior

· All provider requests are made over HTTPS unless you explicitly
  configure an http:// URL.
· No data is sent anywhere except your configured provider endpoint.
· No telemetry, no analytics, no external callbacks.

Local-only operation

· All state lives in your SQLite database and credential file.
· No cloud sync, no account, no registration.

---

Threat Model

SmmSHOVEL explicitly defends against:

Threat Defense
Credential leak via stdout Key is masked in every printed panel
Credential leak via file chmod 0600 on the JSON file
Credential leak via logs API key is never written to logs table
Credential leak via CSV Only order data is exported, never the key
Silent dispatch failure Every error is surfaced with a full explanation
Accidental cancel on Ctrl-C Ctrl-C detaches, never cancels
Ordering against empty wallet Balance is checked pre-flight
Mid-order network drop Poll loop retries, order stays live
ANSI injection All values go through fit() which strips ANSI

SmmSHOVEL explicitly does not defend against:

· A compromised provider endpoint (you must trust your provider).
· A compromised host (if your machine is rooted, all bets are off).
· Screenshots of your terminal (masking is display-only).

---

Operational Security

Recommendations when running SmmSHOVEL in production:

1. Use a dedicated provider account with only the credit you are
   willing to lose.
2. Run as a low-privilege user, not root.
3. Rotate your API key on the provider panel whenever you suspect
   exposure.
4. Delete ~/.smm_shovel.json before sharing your home directory
   in any backup or image.
5. Set SMM_CONFIG to a path inside an encrypted volume if you are
   on a shared machine.
6. Avoid running in a terminal that is being recorded or screenshared.
7. Review the logs table periodically — it is your audit trail.

---

Performance Tuning

SmmSHOVEL is not designed for massive parallel workloads — it is designed
for careful, operator-monitored dispatch. That said, several knobs are
available:

Knob Default When to change
POLL_SECS 10 s Lower to 5 s for high-value orders; raise to 30 s for low-priority
HTTP_TIMEOUT 25 s Raise for slow providers
HTTP_RETRIES 3 Raise for unreliable networks

For batch operations, run multiple instances against different providers
in different terminals — the SQLite database is per-instance and will not
lock unless you point two instances at the same file and the same
order ID.

---

Troubleshooting

"Connection FAIL" at startup

The services request returned an error. Check:

· Your API key is correct (menu 5 to re-enter).
· The URL ends in /api/v2 (or whatever your provider requires).
· Your network allows outbound HTTPS to the provider.

"Balance is 0" warning

Your provider wallet is empty. Either:

· Top up on the provider panel.
· Choose a FREE service (rate = 0) — menu 4 shows how many exist.
· Switch to a different provider with menu 5.

Live progress stuck at 0%

The provider accepted the order but has not started delivering. This is
normal for some panels, which batch-start delivery every few minutes.
Let it run. If status has not moved in 30 minutes, use menu 3 →
Cancel order.

"No matching provider service"

Your provider does not offer the (platform, service) pair you selected.
Try a different service or a different platform. Menu 4 shows per-
platform service counts.

Progress bar renders oddly on Windows

Ensure you are running in Windows Terminal, PowerShell 7, or Windows 10+
cmd.exe. Older consoles may not support the ANSI mode bit — install
Windows Terminal as a workaround.

SQLite "database is locked"

You are running two SmmSHOVEL instances against the same SMM_DB file.
Either run them sequentially or point each instance at its own database
via SMM_DB.

---

FAQ

Q. Does SmmSHOVEL host its own SMM panel?
No. It is a client for an existing panel. You must supply your own
provider API key.

Q. Can SmmSHOVEL order for free?
Yes — if your provider offers free services (rate = 0). SmmSHOVEL will
prefer them automatically. Menu 4 shows the free-service count.

Q. Does Ctrl-C cancel my order?
No. Ctrl-C detaches — the order keeps running at the provider.
Reattach from menu 3.

Q. Where are credentials stored?
~/.smm_shovel.json by default, with 0600 permissions.

Q. Does SmmSHOVEL phone home?
No. The only outbound traffic is to your configured provider endpoint.

Q. Can I run SmmSHOVEL on a headless server?
Yes. Use SSH or tmux. The TUI is entirely terminal-native.

Q. Does it work with non-standard SMM APIs?
Only if they speak SMM API v2 (action=services|add|status|balance|cancel).

Q. Can I modify the source?
Yes — it is MIT-licensed. The file is intentionally a single monolith
so it can be copied, patched, and vendored freely.

---

Roadmap

SmmSHOVEL is intentionally a small tool. It is not trying to become
a framework. The following are under consideration:

☐ Batch order scheduling via a local queue.
☐ Automatic retry of failed orders (with user confirmation).
☐ Per-provider history tracking (multi-key support).
☐ JSONL event stream for external monitoring.
☐ Optional --headless mode for cron-driven dispatch.

If you want to see one of these, open an issue with a concrete use case.

---

Contributing

Contributions are welcome. Before opening a PR, please ensure:

1. The change is small and focused.
2. The single-file architecture is preserved.
3. No new third-party dependencies are added.
4. The change works on Termux, Linux, Windows, and macOS.
5. You have updated the relevant sections of this README.

Development workflow

```bash
git clone https://github.com/your-org/smmshovel.git
cd smmshovel
pip install requests
python main.py     # test interactively
```

There is no test suite — SmmSHOVEL is tested manually against live
providers. If you are modifying the provider client, test against at
least two providers.

---

Code of Conduct

Be respectful. Do not:

· Submit PRs that add tracking, telemetry, or external callbacks.
· Submit PRs that weaken the credential security model.
· Submit PRs that hide errors from the operator.
· Submit PRs that cancel orders on Ctrl-C.

The spirit of the tool is operator agency. Every change should
preserve that.

---

Legal Disclaimer

SmmSHOVEL is a client tool for SMM panels. It does not:

· Provide or resell any social media service.
· Bypass any platform's terms of service on your behalf.
· Generate, fake, or simulate any social media activity.

You are responsible for:

· Complying with the terms of service of Instagram, Facebook, TikTok,
  YouTube, and any other platform you target.
· Complying with the terms of service of your SMM provider.
· Complying with the laws of your jurisdiction regarding digital
  services, consumer protection, and online platforms.

Social media platforms generally prohibit the purchase or automated
generation of engagement. Many jurisdictions regulate or prohibit
such services. Use of this tool may violate the terms of service
of one or more platforms and may be illegal in your jurisdiction.

SmmSHOVEL is provided for educational and research purposes and
to demonstrate how SMM API v2 can be interacted with programmatically.
The authors accept no liability for any consequence of using this
software.

---

Credits

Role Name
Author SYLHETYHACKVENGER (THE-ERROR808)
Design language Terminal-native, box-drawing, ANSI 256
Runtime dependency requests
Persistence SQLite (stdlib)
Protocol SMM API v2

SmmSHOVEL was written as a refinement of an earlier, unpolished
SMM panel client. The present version is a ground-up rebuild focused
on operator clarity, error transparency, and detachable order state.

---

License

```
MIT License

Copyright (c) 2024 SYLHETYHACKVENGER (THE-ERROR808)

Permission is hereby granted, free of charge, to any person obtaining
a copy of this software and associated documentation files (the
"Software"), to deal in the Software without restriction, including
without limitation the rights to use, copy, modify, merge, publish,
distribute, sublicense, and/or sell copies of the Software, and to
permit persons to whom the Software is furnished to do so, subject to
the following conditions:

The above copyright notice and this permission notice shall be
included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS
BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN
ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN
CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

<div align="center">

SMMSHOVEL · S H O V E L

Built for operators. Designed for terminals. Engineered for speed.

Author: SYLHETYHACKVENGER (THE-ERROR808)

⬆ Back to top

</div>
```
