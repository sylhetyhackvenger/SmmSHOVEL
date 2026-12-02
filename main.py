#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, re, sys, csv, json, time, uuid, html, asyncio, sqlite3, socket
import random, hashlib, urllib.parse, subprocess, shutil, itertools, traceback
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter, defaultdict
from threading import Lock

TOOL_NAME = "COMHUNT"
AUTHOR = "SYLHETYHACKVENGER (THE-ERROR808)"

BANNER = r"""
 ██████╗ ██████╗ ███╗   ███╗██╗  ██╗██╗   ██╗███╗   ██╗████████╗
██╔════╝██╔═══██╗████╗ ████║██║  ██║██║   ██║████╗  ██║╚══██╔══╝
██║     ██║   ██║██╔████╔██║███████║██║   ██║██╔██╗ ██║   ██║
██║     ██║   ██║██║╚██╔╝██║██╔══██║██║   ██║██║╚██╗██║   ██║
╚██████╗╚██████╔╝██║ ╚═╝ ██║██║  ██║╚██████╔╝██║ ╚████║   ██║
 ╚═════╝ ╚═════╝ ╚═╝     ╚═╝╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝   ╚═╝
"""

_UA_POOL = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:123.0) Gecko/20100101 Firefox/123.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:122.0) Gecko/20100101 Firefox/122.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36 Edg/122.0.0.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36 Edg/121.0.0.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.3 Safari/605.1.15",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64; rv:123.0) Gecko/20100101 Firefox/123.0",
    "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:123.0) Gecko/20100101 Firefox/123.0",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_3 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.3 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (iPad; CPU OS 17_3 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.3 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (Linux; Android 14; Pixel 8 Pro) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 13; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 12; SM-A525F) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Mobile Safari/537.36",
]

_MOBILE_UA = (
    "Mozilla/5.0 (Linux; Android 13; SM-S918B) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/121.0.0.0 Mobile Safari/537.36"
)
_IG_APP_UA = (
    "Instagram 275.0.0.27.98 Android (33/13; 420dpi; 1080x2400; "
    "samsung; SM-S918B; dm3q; qcom; en_US; 458229234)"
)

_REQUIRED = ["httpx", "vaderSentiment", "tldextract", "rich", "beautifulsoup4", "lxml", "brotli", "socksio"]
_IMPORT_MAP = {"httpx": "httpx", "vaderSentiment": "vaderSentiment", "tldextract": "tldextract",
               "rich": "rich", "beautifulsoup4": "bs4", "lxml": "lxml", "brotli": "brotli", "socksio": "socksio"}


def _can_import(m):
    try:
        __import__(m)
        return True
    except ImportError:
        return False


def _ensure_deps():
    missing = [p for p in _REQUIRED if not _can_import(_IMPORT_MAP.get(p, p.replace("-", "_")))]
    if not missing:
        return
    print(f"[*] Installing: {', '.join(missing)}")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", *missing, "-q", "--disable-pip-version-check"])
    except subprocess.CalledProcessError:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "--break-system-packages", *missing, "-q"])
        except subprocess.CalledProcessError:
            print(f"[!] pip failed. Manual: pip install {' '.join(missing)}")
            sys.exit(1)
    os.execv(sys.executable, [sys.executable] + sys.argv)


_ensure_deps()

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
import httpx
import tldextract
from bs4 import BeautifulSoup
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

console = Console()
SENTIMENT = SentimentIntensityAnalyzer()

_BOILERPLATE = {
    "join the community to add your comment",
    "already a deviant? log in",
    "log in to comment",
    "sign in to comment",
    "be the first to comment",
    "no comments yet",
    "leave a comment",
    "add a comment",
    "post a comment",
    "write a comment",
    "login to comment",
    "you must be logged in",
}

_URL_RE = re.compile(r'https?://[^\s"\'<>]+', re.I)
_EMAIL_RE = re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}')
_IPV4_RE = re.compile(r'\b(?:\d{1,3}\.){3}\d{1,3}\b')
_BTC_RE = re.compile(r'\b(bc1|[13])[a-zA-HJ-NP-Z0-9]{25,62}\b')
_ETH_RE = re.compile(r'\b0x[a-fA-F0-9]{40}\b')
_PHONE_RE = re.compile(r'(?<!\d)(?:\+?\d{1,3}[\s.-]?)?\(?\d{2,4}\)?[\s.-]?\d{3,4}[\s.-]?\d{3,4}(?!\d)')
_TG_RE = re.compile(r'(?:t\.me/|@)([A-Za-z0-9_]{5,32})')
_DISCORD_RE = re.compile(r'(?:discord\.gg/|discord\.com/invite/)([A-Za-z0-9-]+)')


def _is_boilerplate(text):
    t = (text or "").strip().lower()
    if not t:
        return True
    if t in _BOILERPLATE:
        return True
    if len(t) < 15:
        return True
    for b in _BOILERPLATE:
        if b in t and len(t) < len(b) + 40:
            return True
    return False


def _extract_iocs(text):
    text = text or ""
    urls = _URL_RE.findall(text)
    domains = list({tldextract.extract(u).registered_domain
                    for u in urls if tldextract.extract(u).registered_domain})
    return {"urls": urls, "domains": domains, "emails": _EMAIL_RE.findall(text),
            "ipv4": [ip for ip in _IPV4_RE.findall(text) if all(0 <= int(o) <= 255 for o in ip.split("."))],
            "btc": _BTC_RE.findall(text), "eth": _ETH_RE.findall(text),
            "phones": _PHONE_RE.findall(text), "telegram": _TG_RE.findall(text),
            "discord": _DISCORD_RE.findall(text)}


_SUSPICIOUS = {"credential": ["password", "login", "verify account", "reset your", "otp", "2fa code", "seed phrase"],
               "financial": ["crypto", "bitcoin", "wallet", "investment", "guaranteed profit", "airdrop", "giveaway", "usdt"],
               "social_eng": ["click here", "limited time", "act now", "dm me", "whatsapp me", "telegram", "join my"],
               "malicious": ["free download", "crack", "keygen", "hack", "exploit", "nulled", "malware"]}
_WEIGHTS = {"credential": 3, "financial": 3, "social_eng": 2, "malicious": 4}


def _score_threat(text, iocs, sentiment):
    t = (text or "").lower()
    hits, raw = {}, 0
    for cat, kws in _SUSPICIOUS.items():
        m = [k for k in kws if k in t]
        if m:
            hits[cat] = m
            raw += _WEIGHTS[cat] * len(m)
    if iocs.get("urls"):
        raw += 2
    if iocs.get("telegram") or iocs.get("discord"):
        raw += 2
    if iocs.get("btc") or iocs.get("eth"):
        raw += 2
    if sentiment.get("label") == "negative":
        raw += 1
    lvl = min(100, raw * 5)
    b = "high" if lvl >= 60 else ("medium" if lvl >= 25 else "low")
    return {"score": lvl, "level": b, "hits": hits}


def _enrich(comments):
    for c in comments:
        txt = c.get("text", "")
        c["iocs"] = _extract_iocs(txt)
        s = SENTIMENT.polarity_scores(txt or "")
        lbl = "positive" if s["compound"] >= 0.05 else "negative" if s["compound"] <= -0.05 else "neutral"
        c["sentiment"] = {"compound": s["compound"], "label": lbl}
        c["threat"] = _score_threat(txt, c["iocs"], c["sentiment"])
    return comments


class APIKeyStore:
    def __init__(self, path=None):
        self.path = Path(path or os.environ.get("COMHUNT_KEYS", Path.home() / ".comhunt_keys.json"))
        self.data = {}
        self.load()

    def load(self):
        if self.path.exists():
            try:
                self.data = json.loads(self.path.read_text())
            except Exception:
                self.data = {}
        for k in ("GOOGLE_API_KEY", "GOOGLE_CX", "BING_API_KEY", "BRAVE_API_KEY",
                  "GITHUB_TOKEN", "REDDIT_CLIENT_ID", "REDDIT_CLIENT_SECRET",
                  "REDDIT_USER_AGENT", "STACKEXCHANGE_KEY", "YOUTUBE_API_KEY",
                  "MASTODON_TOKEN", "BLUESKY_TOKEN", "HACKERNEWS_KEY",
                  "DEVTO_API_KEY", "SUBSTACK_TOKEN", "STEAM_API_KEY",
                  "VIMEO_TOKEN", "DAILYMOTION_KEY"):
            if os.environ.get(k):
                self.data[k] = os.environ[k]

    def get(self, k, default=None):
        return self.data.get(k, default)

    def has(self, k):
        return bool(self.data.get(k))


class TorManager:
    def __init__(self, port=9050, control=9051):
        self.port = port
        self.control = control
        self.proc = None
        self.available = False
        self.lock = Lock()

    def _which(self):
        for b in ("tor", "tor.exe"):
            p = shutil.which(b)
            if p:
                return p
        return None

    def _pkg_install(self):
        if shutil.which("pkg"):
            try:
                subprocess.check_call(["pkg", "install", "-y", "tor"],
                                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
                return True
            except Exception:
                pass
        if shutil.which("apt"):
            for cmd in (["apt", "install", "-y", "tor"], ["sudo", "apt", "install", "-y", "tor"]):
                try:
                    subprocess.check_call(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=240)
                    return True
                except Exception:
                    continue
        return False

    def _probe(self):
        try:
            s = socket.socket()
            s.settimeout(1.5)
            s.connect(("127.0.0.1", self.port))
            s.close()
            return True
        except Exception:
            return False

    def start(self):
        with self.lock:
            if self.available:
                return True
            if self._probe():
                self.available = True
                return True
            binp = self._which()
            if not binp:
                self._pkg_install()
                binp = self._which()
            if not binp:
                return False
            try:
                self.proc = subprocess.Popen(
                    [binp, "--SocksPort", str(self.port), "--ControlPort", str(self.control)],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                for _ in range(30):
                    time.sleep(0.5)
                    if self._probe():
                        self.available = True
                        return True
            except Exception:
                pass
            return False

    def rotate(self):
        if not self.available:
            return
        try:
            s = socket.socket()
            s.settimeout(3)
            s.connect(("127.0.0.1", self.control))
            s.sendall(b'AUTHENTICATE\r\nSIGNAL NEWNYM\r\nQUIT\r\n')
            s.recv(256)
            s.close()
        except Exception:
            pass

    def proxy(self):
        return f"socks5://127.0.0.1:{self.port}" if self.available else None


class RateLimiter:
    def __init__(self, rate=3.0, burst=6):
        self.rate = rate
        self.burst = burst
        self.tokens = defaultdict(lambda: burst)
        self.last = defaultdict(float)
        self.lock = asyncio.Lock()

    async def acquire(self, host):
        async with self.lock:
            now = time.monotonic()
            el = now - self.last[host]
            self.tokens[host] = min(self.burst, self.tokens[host] + el * self.rate)
            self.last[host] = now
            if self.tokens[host] < 1:
                wait = (1 - self.tokens[host]) / self.rate
                await asyncio.sleep(wait)
                self.tokens[host] = 0
            else:
                self.tokens[host] -= 1


class HardClient:
    def __init__(self, tor=None, cache_path=".comhunt_cache.db", rate=3.0, rotate_every=25,
                 use_tor_by_default=False):
        self.tor = tor
        self.cache = sqlite3.connect(cache_path, check_same_thread=False)
        self.cache.execute(
            "CREATE TABLE IF NOT EXISTS http_cache (url TEXT PRIMARY KEY, body BLOB, status INT, ts REAL)")
        self.cache.commit()
        self.cache_lock = Lock()
        self.limiter = RateLimiter(rate=rate)
        self.client = None
        self._req_count = 0
        self._rotate_every = rotate_every
        self._ua_cycle = itertools.cycle(_UA_POOL)
        self._ua_lock = Lock()
        self._use_tor = use_tor_by_default
        self._semaphore = asyncio.Semaphore(6)

    async def __aenter__(self):
        self.client = httpx.AsyncClient(
            timeout=httpx.Timeout(30.0, connect=12.0),
            follow_redirects=True,
            limits=httpx.Limits(max_connections=16, max_keepalive_connections=8),
            cookies=httpx.Cookies(),
        )
        return self

    async def __aexit__(self, *a):
        if self.client:
            await self.client.aclose()
        self.cache.close()

    def _next_ua(self):
        with self._ua_lock:
            return next(self._ua_cycle)

    def _headers(self, extra=None, ua=None):
        h = {"User-Agent": ua or self._next_ua(),
             "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
             "Accept-Language": "en-US,en;q=0.9",
             "DNT": "1",
             "Connection": "keep-alive",
             "Upgrade-Insecure-Requests": "1"}
        if extra:
            h.update(extra)
        return h

    def _cache_get(self, url, cache_ttl):
        try:
            with self.cache_lock:
                row = self.cache.execute(
                    "SELECT body, status, ts FROM http_cache WHERE url=?", (url,)).fetchone()
            if row and (time.time() - row[2]) < cache_ttl:
                body = row[0]
                if isinstance(body, bytes):
                    try:
                        body = body.decode("utf-8", "replace")
                    except Exception:
                        pass
                return {"url": url, "status": row[1], "text": body, "cached": True}
        except Exception:
            pass
        return None

    def _cache_put(self, url, body, status):
        try:
            with self.cache_lock:
                self.cache.execute("INSERT OR REPLACE INTO http_cache VALUES (?,?,?,?)",
                                   (url, body if isinstance(body, bytes) else body.encode("utf-8"),
                                    status, time.time()))
                self.cache.commit()
        except Exception:
            pass

    async def fetch(self, url, method="GET", headers=None, params=None, data=None, json_body=None,
                    use_cache=True, cache_ttl=900, retries=2, as_text=True,
                    allow_tor_fallback=False, ua=None):
        if use_cache and method == "GET":
            cached = self._cache_get(url, cache_ttl)
            if cached:
                return cached
        host = urllib.parse.urlparse(url).netloc
        last_err = None
        attempts = [None]
        if (self._use_tor and self.tor and self.tor.available):
            attempts = [self.tor.proxy()]
        elif allow_tor_fallback and self.tor and self.tor.available:
            attempts = [None, self.tor.proxy()]

        async with self._semaphore:
            for proxy in attempts:
                for attempt in range(retries):
                    await self.limiter.acquire(host)
                    if self.tor and self.tor.available and self._req_count > 0 and self._req_count % self._rotate_every == 0:
                        self.tor.rotate()
                    self._req_count += 1
                    try:
                        kw = {}
                        if proxy:
                            kw["proxy"] = proxy
                        r = await self.client.request(method, url, headers=self._headers(headers, ua),
                                                      params=params, data=data, json=json_body, **kw)
                        if r.status_code in (403, 429, 503) and proxy is not None:
                            break
                        if r.status_code in (429, 503) and attempt < retries - 1:
                            await asyncio.sleep((2 ** attempt) + random.uniform(0, 1))
                            continue
                        body = r.text if as_text else r.content
                        if use_cache and method == "GET" and r.status_code == 200:
                            self._cache_put(url, body, r.status_code)
                        return {"url": url, "status": r.status_code, "text": body,
                                "headers": dict(r.headers), "cached": False, "proxy": proxy}
                    except Exception as e:
                        last_err = e
                        await asyncio.sleep(0.8 * (attempt + 1))
                if proxy is None:
                    continue
        return {"url": url, "status": 0, "text": "", "error": str(last_err or "unreachable")}


class APIAdapter:
    name = "api"

    def __init__(self, c, keys):
        self.c = c
        self.keys = keys

    async def scrape(self, *a, **kw):
        return {"platform": self.name, "available": False, "reason": "not_implemented", "comments": []}

    def _iso(self, ts):
        try:
            if isinstance(ts, (int, float)):
                return datetime.fromtimestamp(ts, tz=timezone.utc).isoformat()
            return ts
        except Exception:
            return None


class YouTubeAPI(APIAdapter):
    name = "youtube_api"

    async def scrape(self, handle, mp=10, mc=200):
        key = self.keys.get("YOUTUBE_API_KEY")
        if not key:
            return {"platform": "youtube", "available": False, "reason": "no_key", "comments": []}
        h = handle.lstrip("@")
        s = await self.c.fetch("https://www.googleapis.com/youtube/v3/search",
                               params={"part": "snippet", "q": h, "type": "channel",
                                       "maxResults": 1, "key": key}, as_text=True)
        try:
            items = json.loads(s["text"]).get("items", [])
            if not items:
                return {"platform": "youtube", "available": False, "reason": "channel_not_found", "comments": []}
            cid = items[0]["snippet"]["channelId"]
        except Exception:
            return {"platform": "youtube", "available": False, "reason": "search_parse", "comments": []}
        v = await self.c.fetch("https://www.googleapis.com/youtube/v3/search",
                               params={"part": "id", "channelId": cid, "type": "video",
                                       "order": "date", "maxResults": mp, "key": key}, as_text=True)
        try:
            vids = [it["id"]["videoId"] for it in json.loads(v["text"]).get("items", [])]
        except Exception:
            vids = []
        out = []
        for vid in vids:
            t = await self.c.fetch("https://www.googleapis.com/youtube/v3/commentThreads",
                                   params={"part": "snippet,replies", "videoId": vid,
                                           "maxResults": min(mc, 100), "key": key}, as_text=True)
            try:
                for it in json.loads(t["text"]).get("items", []):
                    sn = it["snippet"]["topLevelComment"]["snippet"]
                    out.append({
                        "comment_id": it["id"], "video_id": vid,
                        "author": sn.get("authorDisplayName"),
                        "author_channel_id": sn.get("authorChannelId", {}).get("value"),
                        "text": sn.get("textDisplay", ""),
                        "published_at": self._iso(sn.get("publishedAt")),
                        "likes": sn.get("likeCount", 0),
                        "reply_count": it["snippet"].get("totalReplyCount", 0),
                        "platform": "youtube", "source": "api"
                    })
                    for r_ in it.get("replies", {}).get("comments", []):
                        rs = r_["snippet"]
                        out.append({
                            "comment_id": r_["id"], "video_id": vid,
                            "author": rs.get("authorDisplayName"),
                            "author_channel_id": rs.get("authorChannelId", {}).get("value"),
                            "text": rs.get("textDisplay", ""),
                            "published_at": self._iso(rs.get("publishedAt")),
                            "likes": rs.get("likeCount", 0),
                            "parent_id": it["id"],
                            "platform": "youtube", "source": "api"
                        })
            except Exception:
                pass
            if len(out) >= mc:
                break
        return {"platform": "youtube", "available": True, "channel_id": cid,
                "videos_scanned": len(vids), "comments": out[:mc], "source": "api"}


class RedditAPI(APIAdapter):
    name = "reddit_api"

    async def scrape(self, user, mp=10, mc=200):
        cid = self.keys.get("REDDIT_CLIENT_ID")
        sec = self.keys.get("REDDIT_CLIENT_SECRET")
        ua = self.keys.get("REDDIT_USER_AGENT") or "python:comhunt"
        if not (cid and sec):
            return {"platform": "reddit", "available": False, "reason": "no_key", "comments": []}
        tok_r = await self.c.fetch("https://www.reddit.com/api/v1/access_token",
                                   method="POST",
                                   data={"grant_type": "client_credentials"},
                                   headers={"User-Agent": ua},
                                   )
        try:
            tok = json.loads(tok_r["text"])["access_token"]
        except Exception:
            return {"platform": "reddit", "available": False, "reason": "auth_failed", "comments": []}
        h = {"Authorization": f"bearer {tok}", "User-Agent": ua}
        u = user.lstrip("u/").lstrip("@")
        out = []
        after = None
        while len(out) < mc:
            p = {"limit": 100, "sort": "new"}
            if after:
                p["after"] = after
            r = await self.c.fetch(f"https://oauth.reddit.com/user/{u}/comments",
                                   params=p, headers=h, as_text=True)
            try:
                d = json.loads(r["text"])["data"]
            except Exception:
                break
            kids = d.get("children", [])
            if not kids:
                break
            for c in kids:
                cc = c["data"]
                txt = cc.get("body", "")
                if _is_boilerplate(txt):
                    continue
                out.append({
                    "comment_id": cc.get("id"), "author": cc.get("author"),
                    "author_id": cc.get("author_fullname"),
                    "text": txt,
                    "published_at": self._iso(cc.get("created_utc")),
                    "edited_at": self._iso(cc.get("edited")) if cc.get("edited") else None,
                    "likes": cc.get("score", 0),
                    "reply_count": cc.get("replies", {}).get("data", {}).get("dist", 0)
                                   if isinstance(cc.get("replies"), dict) else 0,
                    "subreddit": cc.get("subreddit"),
                    "parent_id": cc.get("parent_id"),
                    "thread_id": cc.get("link_id"),
                    "platform": "reddit", "source": "api"
                })
                if len(out) >= mc:
                    break
            after = d.get("after")
            if not after:
                break
        return {"platform": "reddit", "available": True, "username": u,
                "comments": out[:mc], "source": "api"}


class GitHubAPI(APIAdapter):
    name = "github_api"

    async def scrape(self, user, mp=10, mc=200):
        h = {"Accept": "application/vnd.github+json"}
        tok = self.keys.get("GITHUB_TOKEN")
        if tok:
            h["Authorization"] = f"Bearer {tok}"
        u = user.lstrip("@")
        r = await self.c.fetch(f"https://api.github.com/users/{u}/events/public",
                               params={"per_page": min(mp, 100)}, headers=h, as_text=True)
        try:
            ev = json.loads(r["text"])
        except Exception:
            ev = []
        out = []
        for e in ev:
            if e.get("type") == "IssueCommentEvent":
                c = e.get("payload", {}).get("comment", {})
                txt = c.get("body", "")
                if _is_boilerplate(txt):
                    continue
                out.append({
                    "comment_id": str(c.get("id")),
                    "author": (c.get("user") or {}).get("login"),
                    "author_id": (c.get("user") or {}).get("id"),
                    "text": txt,
                    "published_at": self._iso(c.get("created_at")),
                    "edited_at": self._iso(c.get("updated_at")),
                    "url": c.get("html_url"),
                    "platform": "github", "source": "api"
                })
                if len(out) >= mc:
                    break
        return {"platform": "github", "available": True, "username": u,
                "comments": out[:mc], "source": "api"}


class StackExchangeAPI(APIAdapter):
    name = "stackexchange_api"

    async def scrape(self, user, mp=10, mc=200):
        key = self.keys.get("STACKEXCHANGE_KEY")
        params = {"inname": user, "site": "stackoverflow"}
        if key:
            params["key"] = key
        r = await self.c.fetch("https://api.stackexchange.com/2.3/users",
                               params=params, as_text=True)
        try:
            items = json.loads(r["text"]).get("items", [])
        except Exception:
            items = []
        uid = None
        for it in items:
            if it.get("display_name", "").lower() == user.lower():
                uid = it["user_id"]
                break
        if not uid:
            return {"platform": "stackoverflow", "available": False, "reason": "not_found", "comments": []}
        p = {"site": "stackoverflow", "pagesize": min(mc, 100), "filter": "withbody"}
        if key:
            p["key"] = key
        r2 = await self.c.fetch(f"https://api.stackexchange.com/2.3/users/{uid}/comments",
                                params=p, as_text=True)
        try:
            items = json.loads(r2["text"]).get("items", [])
        except Exception:
            items = []
        out = []
        for i in items:
            txt = re.sub(r"<[^>]+>", "", i.get("body", ""))
            if _is_boilerplate(txt):
                continue
            out.append({
                "comment_id": str(i.get("comment_id")),
                "author": (i.get("owner") or {}).get("display_name"),
                "author_id": (i.get("owner") or {}).get("user_id"),
                "text": txt,
                "published_at": self._iso(i.get("creation_date")),
                "score": i.get("score", 0),
                "post_id": i.get("post_id"),
                "platform": "stackoverflow", "source": "api"
            })
        return {"platform": "stackoverflow", "available": True, "username": user,
                "comments": out[:mc], "source": "api"}


class MastodonAPI(APIAdapter):
    name = "mastodon_api"

    async def scrape(self, user, mp=10, mc=200, inst="mastodon.social"):
        tok = self.keys.get("MASTODON_TOKEN")
        h = {"Authorization": f"Bearer {tok}"} if tok else {}
        base = f"https://{inst.rstrip('/')}"
        r = await self.c.fetch(f"{base}/api/v1/accounts/lookup",
                               params={"acct": user.lstrip("@")}, headers=h, as_text=True)
        try:
            aid = json.loads(r["text"])["id"]
        except Exception:
            return {"platform": "mastodon", "available": False, "reason": "not_found", "comments": []}
        r2 = await self.c.fetch(f"{base}/api/v1/accounts/{aid}/statuses",
                                params={"limit": min(mp, 40)}, headers=h, as_text=True)
        try:
            sts = json.loads(r2["text"])
        except Exception:
            sts = []
        out = []
        for s in sts[:mp]:
            r3 = await self.c.fetch(f"{base}/api/v1/statuses/{s['id']}/context",
                                    headers=h, as_text=True)
            if r3.get("status") != 200:
                continue
            try:
                desc = json.loads(r3["text"]).get("descendants", [])
            except Exception:
                continue
            for d in desc[:mc]:
                txt = re.sub(r"<[^>]+>", "", d.get("content", ""))
                if _is_boilerplate(txt):
                    continue
                out.append({
                    "comment_id": d.get("id"),
                    "author": (d.get("account") or {}).get("acct"),
                    "author_id": (d.get("account") or {}).get("id"),
                    "text": txt,
                    "published_at": self._iso(d.get("created_at")),
                    "reply_count": d.get("replies_count", 0),
                    "likes": d.get("favourites_count", 0),
                    "parent_id": d.get("in_reply_to_id"),
                    "thread_id": s["id"],
                    "platform": "mastodon", "source": "api"
                })
        return {"platform": "mastodon", "available": True, "username": user,
                "comments": out[:mc], "source": "api"}


class BlueskyAPI(APIAdapter):
    name = "bluesky_api"

    async def scrape(self, handle, mp=10, mc=200):
        candidate = handle.lstrip("@")
        if "." not in candidate:
            candidate = f"{candidate}.bsky.social"
        r = await self.c.fetch("https://public.api.bsky.app/xrpc/com.atproto.identity.resolveHandle",
                               params={"handle": candidate}, as_text=True)
        try:
            did = json.loads(r["text"])["did"]
        except Exception:
            return {"platform": "bluesky", "available": False, "reason": "handle_not_found", "comments": []}
        r2 = await self.c.fetch("https://public.api.bsky.app/xrpc/app.bsky.feed.getAuthorFeed",
                                params={"actor": did, "limit": min(mp, 50)}, as_text=True)
        try:
            feed = json.loads(r2["text"]).get("feed", [])
        except Exception:
            feed = []
        out = []
        for it in feed[:mp]:
            uri = it.get("post", {}).get("uri")
            if not uri:
                continue
            r3 = await self.c.fetch("https://public.api.bsky.app/xrpc/app.bsky.feed.getPostThread",
                                    params={"uri": uri, "depth": 10}, as_text=True)
            try:
                th = json.loads(r3["text"]).get("thread", {})
            except Exception:
                continue
            for rep in (th.get("replies") or [])[:mc]:
                p = rep.get("post", {})
                rec = p.get("record", {}) or {}
                txt = rec.get("text", "")
                if _is_boilerplate(txt):
                    continue
                out.append({
                    "comment_id": p.get("uri", "").split("/")[-1],
                    "author": (p.get("author") or {}).get("handle"),
                    "author_id": (p.get("author") or {}).get("did"),
                    "text": txt,
                    "published_at": self._iso(rec.get("createdAt")),
                    "likes": p.get("likeCount", 0),
                    "reply_count": p.get("replyCount", 0),
                    "parent_id": (p.get("record") or {}).get("reply", {}).get("parent", {}).get("uri"),
                    "thread_id": uri,
                    "platform": "bluesky", "source": "api"
                })
        return {"platform": "bluesky", "available": True, "username": candidate,
                "comments": out[:mc], "source": "api"}


class HackerNewsAPI(APIAdapter):
    name = "hackernews_api"

    async def scrape(self, user, mp=10, mc=200):
        r = await self.c.fetch("https://hn.algolia.com/api/v1/search",
                               params={"tags": f"comment,author_{user}",
                                       "hitsPerPage": min(mc, 100)}, as_text=True)
        try:
            hits = json.loads(r["text"]).get("hits", [])
        except Exception:
            hits = []
        out = []
        for h in hits:
            txt = re.sub(r"<[^>]+>", "", h.get("comment_text", "") or "")
            if _is_boilerplate(txt):
                continue
            out.append({
                "comment_id": h.get("objectID"),
                "author": h.get("author"),
                "text": txt,
                "published_at": self._iso(h.get("created_at")),
                "parent_id": h.get("parent_id"),
                "thread_id": h.get("story_id"),
                "url": h.get("story_url"),
                "platform": "hackernews", "source": "api"
            })
        return {"platform": "hackernews", "available": True, "username": user,
                "comments": out[:mc], "source": "api"}


class WordPressAPI(APIAdapter):
    name = "wordpress_api"

    async def scrape(self, domain, mp=10, mc=200):
        base = domain if domain.startswith("http") else f"https://{domain}"
        r = await self.c.fetch(f"{base.rstrip('/')}/wp-json/wp/v2/comments",
                               params={"per_page": min(mc, 100)}, as_text=True)
        if r.get("status") != 200:
            return {"platform": "wordpress", "available": False, "reason": "wp_api_missing", "comments": []}
        try:
            data = json.loads(r["text"])
            if not isinstance(data, list):
                return {"platform": "wordpress", "available": False, "reason": "not_list", "comments": []}
        except Exception:
            return {"platform": "wordpress", "available": False, "reason": "parse_error", "comments": []}
        out = []
        for c in data:
            txt = BeautifulSoup(c.get("content", {}).get("rendered", ""), "lxml").get_text(" ", strip=True)
            if _is_boilerplate(txt):
                continue
            out.append({
                "comment_id": str(c.get("id")),
                "author": c.get("author_name"),
                "author_id": c.get("author"),
                "text": txt,
                "published_at": self._iso(c.get("date")),
                "parent_id": c.get("parent"),
                "post_id": c.get("post"),
                "url": c.get("link"),
                "platform": "wordpress", "source": "api"
            })
        return {"platform": "wordpress", "available": True, "username": domain,
                "comments": out[:mc], "source": "api"}


class DevToAPI(APIAdapter):
    name = "devto_api"

    async def scrape(self, user, mp=10, mc=200):
        h = {"api-key": self.keys.get("DEVTO_API_KEY", "")} if self.keys.get("DEVTO_API_KEY") else {}
        u = user.lstrip("@")
        r = await self.c.fetch("https://dev.to/api/articles",
                               params={"username": u, "per_page": mp}, headers=h, as_text=True)
        try:
            arts = json.loads(r["text"])
        except Exception:
            arts = []
        out = []
        for a in arts[:mp]:
            r2 = await self.c.fetch("https://dev.to/api/comments",
                                    params={"a_id": a.get("id")}, headers=h, as_text=True)
            try:
                for c in json.loads(r2["text"]):
                    txt = re.sub(r"<[^>]+>", "", c.get("body_html", ""))
                    if _is_boilerplate(txt):
                        continue
                    out.append({
                        "comment_id": str(c.get("id_code")),
                        "author": (c.get("user") or {}).get("username"),
                        "author_id": (c.get("user") or {}).get("user_id"),
                        "text": txt,
                        "published_at": self._iso(c.get("created_at")),
                        "parent_id": (c.get("children") or [{}])[0].get("id_code")
                                     if c.get("children") else None,
                        "thread_id": str(a.get("id")),
                        "platform": "devto", "source": "api"
                    })
            except Exception:
                pass
            if len(out) >= mc:
                break
        return {"platform": "devto", "available": True, "username": u,
                "comments": out[:mc], "source": "api"}


class SubstackAPI(APIAdapter):
    name = "substack_api"

    async def scrape(self, sub, mp=10, mc=200):
        s = sub.lstrip("@")
        r = await self.c.fetch(f"https://{s}.substack.com/api/v1/posts",
                               params={"limit": mp}, as_text=True)
        try:
            posts = json.loads(r["text"])
        except Exception:
            posts = []
        out = []
        for p in posts[:mp]:
            r2 = await self.c.fetch(f"https://{s}.substack.com/api/v1/posts/{p.get('id')}/comments",
                                    as_text=True)
            try:
                for c in json.loads(r2["text"]):
                    txt = c.get("body", "")
                    if _is_boilerplate(txt):
                        continue
                    out.append({
                        "comment_id": str(c.get("id")),
                        "author": (c.get("commenter") or {}).get("name"),
                        "author_id": (c.get("commenter") or {}).get("id"),
                        "text": txt,
                        "published_at": self._iso(c.get("created_at")),
                        "parent_id": (c.get("parent_comment_id") or None),
                        "thread_id": str(p.get("id")),
                        "platform": "substack", "source": "api"
                    })
            except Exception:
                pass
            if len(out) >= mc:
                break
        return {"platform": "substack", "available": True, "username": s,
                "comments": out[:mc], "source": "api"}


class DailymotionAPI(APIAdapter):
    name = "dailymotion_api"

    async def scrape(self, user, mp=10, mc=200):
        r = await self.c.fetch("https://api.dailymotion.com/videos",
                               params={"search": user, "limit": mp, "fields": "id,title"},
                               as_text=True)
        try:
            vids = json.loads(r["text"]).get("list", [])
        except Exception:
            vids = []
        out = []
        for vid in vids[:mp]:
            r2 = await self.c.fetch(f"https://api.dailymotion.com/video/{vid['id']}/comments",
                                    params={"limit": mc}, as_text=True)
            try:
                for c in json.loads(r2["text"]).get("list", []):
                    txt = c.get("message", "")
                    if _is_boilerplate(txt):
                        continue
                    out.append({
                        "comment_id": c.get("id"),
                        "author": c.get("username"),
                        "text": txt,
                        "published_at": self._iso(c.get("created_time")),
                        "parent_id": c.get("parent_id"),
                        "thread_id": vid["id"],
                        "platform": "dailymotion", "source": "api"
                    })
            except Exception:
                pass
            if len(out) >= mc:
                break
        return {"platform": "dailymotion", "available": True, "username": user,
                "comments": out[:mc], "source": "api"}


class LemmyAPI(APIAdapter):
    name = "lemmy_api"

    async def scrape(self, user, mp=10, mc=200, inst="lemmy.world"):
        base = f"https://{inst.rstrip('/')}"
        r = await self.c.fetch(f"{base}/api/v3/user",
                               params={"username": user.lstrip("@")}, as_text=True)
        try:
            pid = json.loads(r["text"])["person"]["id"]
        except Exception:
            return {"platform": "lemmy", "available": False, "reason": "not_found", "comments": []}
        r2 = await self.c.fetch(f"{base}/api/v3/comment/list",
                                params={"creator_id": pid, "limit": min(mc, 50)}, as_text=True)
        try:
            cs = json.loads(r2["text"]).get("comments", [])
        except Exception:
            cs = []
        out = []
        for c in cs:
            cm = c.get("comment", {})
            txt = cm.get("content", "")
            if _is_boilerplate(txt):
                continue
            out.append({
                "comment_id": cm.get("id"),
                "author": (c.get("creator") or {}).get("name"),
                "author_id": (c.get("creator") or {}).get("id"),
                "text": txt,
                "published_at": self._iso(cm.get("published")),
                "parent_id": cm.get("parent_id"),
                "thread_id": cm.get("post_id"),
                "platform": "lemmy", "source": "api"
            })
        return {"platform": "lemmy", "available": True, "username": user,
                "comments": out[:mc], "source": "api"}


class VimeoAPI(APIAdapter):
    name = "vimeo_api"

    async def scrape(self, user, mp=10, mc=200):
        tok = self.keys.get("VIMEO_TOKEN")
        h = {"Authorization": f"bearer {tok}"} if tok else {}
        r = await self.c.fetch("https://api.vimeo.com/users",
                               params={"query": user.lstrip("@"), "per_page": 1},
                               headers=h, as_text=True)
        try:
            users = json.loads(r["text"]).get("data", [])
            if not users:
                return {"platform": "vimeo", "available": False, "reason": "not_found", "comments": []}
            uid = users[0]["uri"].split("/")[-1]
        except Exception:
            return {"platform": "vimeo", "available": False, "reason": "api_unavailable", "comments": []}
        out = []
        r2 = await self.c.fetch(f"https://api.vimeo.com/users/{uid}/videos",
                                params={"per_page": mp}, headers=h, as_text=True)
        try:
            vids = json.loads(r2["text"]).get("data", [])
        except Exception:
            vids = []
        for v in vids[:mp]:
            vid = v["uri"].split("/")[-1]
            r3 = await self.c.fetch(f"https://api.vimeo.com/videos/{vid}/comments",
                                    params={"per_page": mc}, headers=h, as_text=True)
            try:
                for c in json.loads(r3["text"]).get("data", []):
                    txt = c.get("text", "")
                    if _is_boilerplate(txt):
                        continue
                    out.append({
                        "comment_id": c.get("uri", "").split("/")[-1],
                        "author": (c.get("user") or {}).get("name"),
                        "author_id": (c.get("user") or {}).get("uri", "").split("/")[-1],
                        "text": txt,
                        "published_at": self._iso(c.get("created_on")),
                        "parent_id": (c.get("metadata") or {}).get("connections", {})
                                     .get("replies", {}).get("uri", "").split("/")[-1] or None,
                        "thread_id": vid,
                        "platform": "vimeo", "source": "api"
                    })
            except Exception:
                pass
            if len(out) >= mc:
                break
        return {"platform": "vimeo", "available": True, "username": user,
                "comments": out[:mc], "source": "api"}


class SteamAPI(APIAdapter):
    name = "steam_api"

    async def scrape(self, user, mp=10, mc=200):
        key = self.keys.get("STEAM_API_KEY")
        if not key:
            return {"platform": "steam", "available": False, "reason": "no_key", "comments": []}
        u = user.lstrip("@")
        r = await self.c.fetch("https://api.steampowered.com/ISteamUser/ResolveVanityURL/v1/",
                               params={"key": key, "vanityurl": u}, as_text=True)
        try:
            steamid = json.loads(r["text"])["response"]["steamid"]
        except Exception:
            return {"platform": "steam", "available": False, "reason": "not_found", "comments": []}
        r2 = await self.c.fetch("https://api.steampowered.com/IPlayerService/GetRecentlyPlayedGames/v1/",
                                params={"key": key, "steamid": steamid}, as_text=True)
        return {"platform": "steam", "available": True, "username": u, "steamid": steamid,
                "comments": [], "source": "api",
                "reason": "steam comments require per-profile crawling; metadata fetched"}


class APIInterrogator:
    def __init__(self, c, keys):
        self.c = c
        self.keys = keys
        self.adapters = {
            "youtube": YouTubeAPI(c, keys),
            "reddit": RedditAPI(c, keys),
            "github": GitHubAPI(c, keys),
            "stackoverflow": StackExchangeAPI(c, keys),
            "mastodon": MastodonAPI(c, keys),
            "bluesky": BlueskyAPI(c, keys),
            "hackernews": HackerNewsAPI(c, keys),
            "wordpress": WordPressAPI(c, keys),
            "devto": DevToAPI(c, keys),
            "substack": SubstackAPI(c, keys),
            "dailymotion": DailymotionAPI(c, keys),
            "lemmy": LemmyAPI(c, keys),
            "vimeo": VimeoAPI(c, keys),
            "steam": SteamAPI(c, keys),
        }

    async def query(self, platform, user, mp=10, mc=200, **kw):
        a = self.adapters.get(platform)
        if not a:
            return {"platform": platform, "available": False, "reason": "no_adapter", "comments": []}
        try:
            return await a.scrape(user, mp=mp, mc=mc, **kw)
        except Exception as e:
            return {"platform": platform, "available": False,
                    "reason": f"api_error:{e}", "comments": []}


class YouTubeNative:
    INNERTUBE = "https://www.youtube.com/youtubei/v1"
    CTX = {"client": {"clientName": "WEB", "clientVersion": "2.20240304.00.00", "hl": "en", "gl": "US"}}

    def __init__(self, c):
        self.c = c

    async def _it(self, ep, payload, extra=None):
        url = f"{self.INNERTUBE}/{ep}?key=AIzaSyAO_FJ2SlqU8Q4STEHLGCilw_Y9_11qcW8&prettyPrint=false"
        body = {"context": self.CTX, **payload}
        r = await self.c.fetch(url, method="POST", json_body=body,
                               headers={"Content-Type": "application/json",
                                        "X-YouTube-Client-Name": "1",
                                        "X-YouTube-Client-Version": "2.20240304.00.00",
                                        **(extra or {})}, as_text=True)
        try:
            return json.loads(r["text"])
        except Exception:
            return {}

    async def validate(self, handle):
        h = handle.lstrip("@")
        candidates = []
        if h.startswith("UC"):
            candidates.append(f"https://www.youtube.com/channel/{h}")
        candidates.extend([
            f"https://www.youtube.com/@{h}",
            f"https://www.youtube.com/c/{h}",
            f"https://www.youtube.com/user/{h}",
        ])
        last_err = None
        for url in candidates:
            r = await self.c.fetch(url)
            if r.get("status") == 200:
                txt = r.get("text", "")
                m = re.search(r'"channelId":"(UC[\w-]{20,})"', txt) or \
                    re.search(r'"externalId":"(UC[\w-]{20,})"', txt)
                if m:
                    return {"available": True, "channel_id": m.group(1), "url": url}
            last_err = f"http_{r.get('status')}"
        r = await self.c.fetch("https://www.youtube.com/results",
                               params={"search_query": handle})
        if r.get("status") == 200:
            m = re.search(r'"channelId":"(UC[\w-]{20,})"', r.get("text", ""))
            if m:
                return {"available": True, "channel_id": m.group(1),
                        "url": f"https://www.youtube.com/channel/{m.group(1)}"}
        return {"available": False, "reason": last_err or "not_found"}

    async def videos(self, cid, mx):
        d = await self._it("browse", {"browseId": cid, "params": "EgZ2aWRlb3PyBgQKAjoA"})
        vids = []
        try:
            tabs = d.get("contents", {}).get("twoColumnBrowseResultsRenderer", {}).get("tabs", [])
            for tab in tabs:
                if "tabRenderer" not in tab:
                    continue
                content = tab["tabRenderer"].get("content", {})
                for sec in content.get("sectionListRenderer", {}).get("contents", []):
                    for it in sec.get("itemSectionRenderer", {}).get("contents", []):
                        for g in it.get("gridRenderer", {}).get("items", []):
                            v = g.get("gridVideoRenderer", {}).get("videoId")
                            if v:
                                vids.append(v)
                                if len(vids) >= mx:
                                    return vids
        except Exception:
            pass
        return vids[:mx]

    async def comments(self, vid, mx):
        r = await self.c.fetch(f"https://www.youtube.com/watch?v={vid}")
        if r.get("status") != 200:
            return []
        m = re.search(r'var ytInitialData = ({.+?});</script>', r["text"], re.S) or \
            re.search(r'ytInitialData"\]\s*=\s*({.+?});', r["text"], re.S)
        if not m:
            return []
        try:
            yt = json.loads(m.group(1))
        except Exception:
            return []
        tok = None

        def walk(o):
            nonlocal tok
            if isinstance(o, dict):
                if "continuationItemRenderer" in o:
                    try:
                        tok = o["continuationItemRenderer"]["continuationEndpoint"]["continuationCommand"]["token"]
                        return True
                    except KeyError:
                        pass
                for v in o.values():
                    if walk(v):
                        return True
            elif isinstance(o, list):
                for v in o:
                    if walk(v):
                        return True
            return False

        walk(yt)
        out = []
        while tok and len(out) < mx:
            d = await self._it("next", {"continuation": tok})
            if not d:
                break
            try:
                a = d["onResponseReceivedEndpoints"][0]
                items = (a.get("appendContinuationItemsAction") or
                         a.get("reloadContinuationItemsCommand") or {}).get("continuationItems", [])
            except (KeyError, IndexError):
                break
            ntok = None
            for it in items:
                cvm = it.get("commentThreadRenderer", {}).get("comment", {}).get("commentRenderer")
                if not cvm:
                    if "continuationItemRenderer" in it:
                        try:
                            ntok = it["continuationItemRenderer"]["continuationEndpoint"]["continuationCommand"]["token"]
                        except KeyError:
                            pass
                    continue
                try:
                    txt = "".join(x.get("text", "") for x in cvm["contentText"]["runs"])
                    if _is_boilerplate(txt):
                        continue
                    out.append({"comment_id": cvm.get("commentId"), "video_id": vid,
                                "author": cvm["authorText"]["simpleText"], "text": txt,
                                "published_at": cvm.get("publishedTimeText", {}).get("runs", [{}])[0].get("text", ""),
                                "likes": int(re.sub(r"\D", "", cvm.get("voteCount", {}).get("simpleText", "0")) or 0),
                                "platform": "youtube"})
                except (KeyError, IndexError):
                    pass
                if len(out) >= mx:
                    break
            tok = ntok
            if not tok:
                break
            await asyncio.sleep(0.3)
        return out

    async def scrape(self, h, mp=10, mc=200):
        v = await self.validate(h)
        if not v["available"]:
            return {"platform": "youtube", "comments": [], "available": False,
                    "reason": v["reason"]}
        vids = await self.videos(v["channel_id"], mp)
        out = []
        for vid in vids:
            cs = await self.comments(vid, mc)
            out.extend(cs)
            if cs:
                console.print(f"  [dim]YT {vid}: {len(cs)}[/]")
        return {"platform": "youtube", "available": True, "channel_id": v["channel_id"],
                "videos_scanned": len(vids), "comments": out}


class InstagramNative:
    BASE = "https://www.instagram.com"

    def __init__(self, c):
        self.c = c
        self.csrf = None

    async def _boot(self):
        if self.csrf:
            return
        r = await self.c.fetch(self.BASE + "/", ua=_IG_APP_UA)
        if r.get("status") == 200:
            sc = r.get("headers", {}).get("set-cookie", "")
            if isinstance(sc, str):
                sc = [sc]
            for ck in sc:
                m = re.search(r"csrftoken=([^;,\s]+)", ck)
                if m:
                    self.csrf = m.group(1)
                    return

    def _h(self):
        h = {"X-IG-App-ID": "936619743392459",
             "X-Requested-With": "XMLHttpRequest",
             "Referer": "https://www.instagram.com/"}
        if self.csrf:
            h["X-CSRFToken"] = self.csrf
        return h

    async def _uid(self, u):
        await self._boot()
        r = await self.c.fetch(f"{self.BASE}/api/v1/users/web_profile_info/",
                               params={"username": u.lstrip("@")}, headers=self._h(),
                               ua=_IG_APP_UA)
        try:
            j = json.loads(r["text"])
            return j["data"]["user"]["id"], j["data"]["user"]
        except Exception:
            return None, None

    async def validate(self, u):
        uid, _ = await self._uid(u)
        if not uid:
            return {"available": False, "reason": "profile_api_403_or_missing"}
        return {"available": True, "uid": uid}

    async def posts(self, uid, mx):
        r = await self.c.fetch(f"{self.BASE}/api/v1/feed/user/{uid}/",
                               params={"count": mx}, headers=self._h(),
                               ua=_IG_APP_UA)
        try:
            return [{"shortcode": it["code"]} for it in json.loads(r["text"]).get("items", [])][:mx]
        except Exception:
            return []

    async def comments(self, sc, mx):
        r = await self.c.fetch(f"{self.BASE}/p/{sc}/", headers=self._h(), ua=_IG_APP_UA)
        m = re.search(r'"media_id":"(\d+)"', r.get("text", "")) or \
            re.search(r'"id":"(\d+)_\d+"', r.get("text", ""))
        if not m:
            return []
        mid = m.group(1)
        out = []
        url = f"{self.BASE}/api/v1/media/{mid}/comments/"
        params = {"can_support_threading": "true"}
        while url and len(out) < mx:
            r = await self.c.fetch(url, params=params, headers=self._h(), ua=_IG_APP_UA)
            try:
                d = json.loads(r["text"])
                for c in d.get("comments", []):
                    txt = c.get("text", "")
                    if _is_boilerplate(txt):
                        continue
                    out.append({"comment_id": str(c.get("pk")),
                                "author": c.get("user", {}).get("username"),
                                "text": txt,
                                "published_at": datetime.fromtimestamp(
                                    c.get("created_at", 0), tz=timezone.utc).isoformat()
                                if c.get("created_at") else None,
                                "likes": c.get("comment_like_count", 0),
                                "platform": "instagram"})
                if not d.get("has_more_comments"):
                    break
                nxt = d.get("next_max_id")
                if not nxt:
                    break
                params["max_id"] = nxt
            except Exception:
                break
            await asyncio.sleep(1.5)
        return out

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "instagram", "comments": [], "available": False,
                    "reason": v["reason"]}
        ps = await self.posts(v["uid"], mp)
        out = []
        for p in ps:
            cs = await self.comments(p["shortcode"], mc)
            out.extend(cs)
            if cs:
                console.print(f"  [dim]IG {p['shortcode']}: {len(cs)}[/]")
            await asyncio.sleep(1.2)
        return {"platform": "instagram", "available": True, "username": u.lstrip("@"),
                "posts_scanned": len(ps), "comments": out}


class TikTokNative:
    BASE = "https://www.tiktok.com"

    def __init__(self, c):
        self.c = c

    async def validate(self, u):
        u = u.lstrip("@")
        r = await self.c.fetch(f"{self.BASE}/@{u}", ua=_MOBILE_UA)
        if r.get("status") == 200:
            txt = r.get("text", "")
            if "Couldn't find this account" not in txt and "404" not in txt[:2000]:
                m = re.search(r'"secUid":"([^"]+)"', txt)
                if m:
                    return {"available": True, "secUid": m.group(1), "username": u}
        r = await self.c.fetch(f"{self.BASE}/api/user/detail/",
                               params={"uniqueId": u}, ua=_MOBILE_UA,
                               headers={"Referer": f"{self.BASE}/@{u}"})
        try:
            j = json.loads(r["text"])
            user = (j.get("userInfo") or {}).get("user") or {}
            sec = user.get("secUid")
            if sec:
                return {"available": True, "secUid": sec, "username": u}
        except Exception:
            pass
        return {"available": False, "reason": "secUid_missing"}

    async def videos(self, sec, mx):
        r = await self.c.fetch(f"{self.BASE}/api/post/item_list/",
                               params={"secUid": sec, "count": mx, "cursor": 0, "coverFormat": 2},
                               headers={"Referer": f"{self.BASE}/"}, ua=_MOBILE_UA)
        if r.get("status") != 200:
            return []
        try:
            return [{"aweme_id": it["id"]} for it in json.loads(r["text"]).get("itemList", [])][:mx]
        except Exception:
            return []

    async def comments(self, aid, mx):
        out = []
        cur = 0
        while len(out) < mx:
            r = await self.c.fetch(f"{self.BASE}/api/comment/list/",
                                   params={"aweme_id": aid, "count": min(50, mx), "cursor": cur,
                                           "aid": 1988, "app_language": "en",
                                           "app_name": "tiktok_web", "browser_language": "en-US"},
                                   headers={"Referer": f"{self.BASE}/video/{aid}"},
                                   ua=_MOBILE_UA)
            if r.get("status") != 200:
                break
            try:
                d = json.loads(r["text"])
                batch = d.get("comments", [])
                if not batch:
                    break
                for c in batch:
                    txt = c.get("text", "")
                    if _is_boilerplate(txt):
                        continue
                    out.append({"comment_id": c.get("cid"), "video_id": aid,
                                "author": (c.get("user") or {}).get("unique_id"),
                                "text": txt,
                                "published_at": datetime.fromtimestamp(
                                    c.get("create_time", 0), tz=timezone.utc).isoformat()
                                if c.get("create_time") else None,
                                "likes": c.get("digg_count", 0),
                                "platform": "tiktok"})
                if not d.get("has_more"):
                    break
                cur = d.get("cursor", 0)
            except Exception:
                break
            await asyncio.sleep(1.5)
        return out

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "tiktok", "comments": [], "available": False,
                    "reason": v["reason"]}
        vs = await self.videos(v["secUid"], mp)
        out = []
        for vid in vs:
            cs = await self.comments(vid["aweme_id"], mc)
            out.extend(cs)
            if cs:
                console.print(f"  [dim]TT {vid['aweme_id']}: {len(cs)}[/]")
            await asyncio.sleep(1.5)
        return {"platform": "tiktok", "available": True, "username": v["username"],
                "videos_scanned": len(vs), "comments": out}


class XNative:
    BEARER = "AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA"

    def __init__(self, c):
        self.c = c
        self.guest = None

    async def _gt(self):
        if self.guest:
            return self.guest
        await self.c.fetch("https://x.com/")
        r = await self.c.fetch("https://api.x.com/1.1/guest/activate.json", method="POST",
                               headers={"Authorization": f"Bearer {self.BEARER}"},
                               as_text=True)
        try:
            self.guest = json.loads(r["text"])["guest_token"]
            return self.guest
        except Exception:
            return None

    async def _h(self):
        gt = await self._gt()
        if not gt:
            return None
        return {"Authorization": f"Bearer {self.BEARER}", "x-guest-token": gt,
                "x-twitter-active-user": "yes", "x-twitter-client-language": "en"}

    async def validate(self, u):
        h = await self._h()
        if not h:
            return {"available": False, "reason": "guest_token_unavailable"}
        r = await self.c.fetch("https://api.x.com/1.1/users/show.json",
                               params={"screen_name": u.lstrip("@")}, headers=h,
                               as_text=True)
        try:
            uid = json.loads(r["text"])["id_str"]
            return {"available": True, "uid": uid}
        except Exception:
            return {"available": False, "reason": "user_not_found_or_403"}

    async def tweets(self, uid, mx):
        h = await self._h()
        if not h:
            return []
        r = await self.c.fetch(f"https://api.x.com/2/users/{uid}/tweets",
                               params={"max_results": min(mx, 100),
                                       "tweet.fields": "conversation_id,created_at"},
                               headers=h, as_text=True)
        try:
            return json.loads(r["text"]).get("data", [])
        except Exception:
            return []

    async def replies(self, cid, mx):
        h = await self._h()
        if not h:
            return []
        r = await self.c.fetch("https://api.x.com/2/tweets/search/recent",
                               params={"query": f"conversation_id:{cid} -is:retweet",
                                       "max_results": min(mx, 100),
                                       "tweet.fields": "author_id,created_at,public_metrics,text",
                                       "expansions": "author_id", "user.fields": "username,name"},
                               headers=h, as_text=True)
        try:
            j = json.loads(r["text"])
            users = {u["id"]: u for u in j.get("includes", {}).get("users", [])}
            out = []
            for t in j.get("data", []):
                a = users.get(t.get("author_id"), {})
                txt = t.get("text", "")
                if _is_boilerplate(txt):
                    continue
                out.append({"comment_id": t["id"], "conversation_id": cid,
                            "author": a.get("username") or a.get("name"),
                            "text": txt,
                            "published_at": t.get("created_at"),
                            "likes": t.get("public_metrics", {}).get("like_count", 0),
                            "platform": "x"})
            return out
        except Exception:
            return []

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "x", "comments": [], "available": False,
                    "reason": v["reason"]}
        ts = await self.tweets(v["uid"], mp)
        out = []
        for t in ts[:mp]:
            out.extend(await self.replies(t.get("conversation_id") or t["id"], mc))
            await asyncio.sleep(2)
        return {"platform": "x", "available": True, "username": u.lstrip("@"),
                "posts_scanned": len(ts), "comments": out}


class RedditNative:
    UA = "python:comhunt (by /u/comhunt)"

    def __init__(self, c):
        self.c = c

    async def validate(self, u):
        u = u.lstrip("u/").lstrip("@")
        r = await self.c.fetch(f"https://www.reddit.com/user/{u}/about.json",
                               headers={"User-Agent": self.UA,
                                        "Accept": "application/json"})
        if r.get("status") != 200:
            return {"available": False, "reason": f"http_{r.get('status')}"}
        try:
            j = json.loads(r["text"])
            if j.get("error") == 404 or not j.get("data"):
                return {"available": False, "reason": "not_found"}
            return {"available": True, "real": j["data"]["name"]}
        except Exception:
            return {"available": False, "reason": "parse_error"}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "reddit", "comments": [], "available": False,
                    "reason": v["reason"]}
        real = v["real"]
        out = []
        after = None
        while len(out) < mc:
            p = {"limit": 100, "sort": "new"}
            if after:
                p["after"] = after
            r = await self.c.fetch(f"https://www.reddit.com/user/{real}/comments.json",
                                   params=p,
                                   headers={"User-Agent": self.UA,
                                            "Accept": "application/json"})
            try:
                d = json.loads(r["text"])["data"]
            except Exception:
                break
            kids = d.get("children", [])
            if not kids:
                break
            for c in kids:
                cc = c["data"]
                txt = cc.get("body", "")
                if _is_boilerplate(txt):
                    continue
                out.append({"comment_id": cc.get("id"), "author": cc.get("author"),
                            "text": txt,
                            "published_at": datetime.fromtimestamp(
                                cc.get("created_utc", 0), tz=timezone.utc).isoformat()
                            if cc.get("created_utc") else None,
                            "likes": cc.get("score", 0), "subreddit": cc.get("subreddit"),
                            "platform": "reddit"})
                if len(out) >= mc:
                    break
            after = d.get("after")
            if not after:
                break
            await asyncio.sleep(1.2)
        return {"platform": "reddit", "available": True, "username": real,
                "posts_scanned": mp, "comments": out}


class FacebookNative:
    M = "https://mbasic.facebook.com"

    def __init__(self, c):
        self.c = c

    async def validate(self, u):
        r = await self.c.fetch(f"{self.M}/{u.lstrip('@')}", ua=_MOBILE_UA)
        if r.get("status") != 200:
            return {"available": False, "reason": f"http_{r.get('status')}"}
        txt = r.get("text", "").lower()
        if "log in" in txt[:3000] or "login" in txt[:3000]:
            return {"available": False, "reason": "login_wall"}
        if "page isn't available" in txt or "content isn't available" in txt:
            return {"available": False, "reason": "page_unavailable"}
        return {"available": True, "text": r.get("text", "")}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "facebook", "comments": [], "available": False,
                    "reason": v["reason"]}
        soup = BeautifulSoup(v["text"], "lxml")
        pls = []
        for a in soup.find_all("a", href=True):
            hr = a["href"]
            if "/story.php" in hr or "/permalink.php" in hr:
                f = urllib.parse.urljoin(self.M, hr)
                if f not in pls:
                    pls.append(f)
            if len(pls) >= mp:
                break
        out = []
        for pl in pls:
            pr = await self.c.fetch(pl, ua=_MOBILE_UA)
            if pr.get("status") != 200:
                continue
            ps = BeautifulSoup(pr.get("text", ""), "lxml")
            for div in ps.find_all("div", id=re.compile(r"comment_body_")):
                txt = div.get_text(" ", strip=True)
                if _is_boilerplate(txt):
                    continue
                au = None
                par = div.find_parent()
                if par:
                    a = par.find("a", href=re.compile(r"/profile\.php|/[\w.]+$"))
                    if a:
                        au = a.get_text(strip=True)
                out.append({"comment_id": div.get("id", "").replace("comment_body_", ""),
                            "author": au, "text": txt, "published_at": None,
                            "likes": 0, "platform": "facebook"})
            await asyncio.sleep(1.2)
        return {"platform": "facebook", "available": True, "username": u,
                "posts_scanned": len(pls), "comments": out}


class BlueskyNative:
    API = "https://public.api.bsky.app/xrpc"

    def __init__(self, c):
        self.c = c

    async def validate(self, h):
        candidate = h.lstrip("@")
        if not candidate.endswith(".bsky.social") and "." not in candidate:
            candidate = f"{candidate}.bsky.social"
        r = await self.c.fetch(f"{self.API}/com.atproto.identity.resolveHandle",
                               params={"handle": candidate}, as_text=True)
        try:
            return {"available": True, "did": json.loads(r["text"])["did"],
                    "handle": candidate}
        except Exception:
            return {"available": False, "reason": "handle_not_found"}

    async def scrape(self, h, mp=10, mc=200):
        v = await self.validate(h)
        if not v["available"]:
            return {"platform": "bluesky", "comments": [], "available": False,
                    "reason": v["reason"]}
        r = await self.c.fetch(f"{self.API}/app.bsky.feed.getAuthorFeed",
                               params={"actor": v["did"], "limit": min(mp, 50)},
                               as_text=True)
        try:
            feed = json.loads(r["text"]).get("feed", [])
        except Exception:
            return {"platform": "bluesky", "comments": [], "available": True,
                    "reason": "feed_failed"}
        out = []
        for it in feed[:mp]:
            uri = it.get("post", {}).get("uri")
            if not uri:
                continue
            r2 = await self.c.fetch(f"{self.API}/app.bsky.feed.getPostThread",
                                    params={"uri": uri, "depth": 10}, as_text=True)
            try:
                th = json.loads(r2["text"]).get("thread", {})
            except Exception:
                continue
            for rep in (th.get("replies") or [])[:mc]:
                p = rep.get("post", {})
                rec = p.get("record", {}) or {}
                txt = rec.get("text", "")
                if _is_boilerplate(txt):
                    continue
                out.append({"comment_id": p.get("uri", "").split("/")[-1],
                            "author": (p.get("author") or {}).get("handle"),
                            "text": txt,
                            "published_at": rec.get("createdAt"),
                            "platform": "bluesky"})
            await asyncio.sleep(0.6)
        return {"platform": "bluesky", "available": True, "username": v["handle"],
                "posts_scanned": len(feed), "comments": out}


class MastodonNative:
    def __init__(self, c, inst="mastodon.social"):
        self.c = c
        self.inst = inst.rstrip("/")

    async def validate(self, u):
        r = await self.c.fetch(f"https://{self.inst}/api/v1/accounts/lookup",
                               params={"acct": u.lstrip("@")}, as_text=True)
        try:
            return {"available": True, "aid": json.loads(r["text"])["id"]}
        except Exception:
            return {"available": False, "reason": "not_found"}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "mastodon", "comments": [], "available": False,
                    "reason": v["reason"]}
        r = await self.c.fetch(f"https://{self.inst}/api/v1/accounts/{v['aid']}/statuses",
                               params={"limit": min(mp, 40)}, as_text=True)
        try:
            sts = json.loads(r["text"])
        except Exception:
            return {"platform": "mastodon", "comments": [], "available": True,
                    "reason": "statuses_failed"}
        out = []
        for s in sts[:mp]:
            r2 = await self.c.fetch(f"https://{self.inst}/api/v1/statuses/{s['id']}/context",
                                    as_text=True)
            if r2.get("status") != 200:
                continue
            try:
                desc = json.loads(r2["text"]).get("descendants", [])
            except Exception:
                continue
            for d in desc[:mc]:
                txt = re.sub(r"<[^>]+>", "", d.get("content", ""))
                if _is_boilerplate(txt):
                    continue
                out.append({"comment_id": d.get("id"),
                            "author": (d.get("account") or {}).get("acct"),
                            "text": txt,
                            "published_at": d.get("created_at"),
                            "platform": "mastodon"})
            await asyncio.sleep(0.8)
        return {"platform": "mastodon", "available": True, "username": u.lstrip("@"),
                "posts_scanned": len(sts), "comments": out}


class HackerNewsNative:
    def __init__(self, c):
        self.c = c

    async def validate(self, u):
        r = await self.c.fetch(f"https://hacker-news.firebaseio.com/v0/user/{u}.json",
                               as_text=True)
        try:
            j = json.loads(r["text"])
            if j is None:
                return {"available": False, "reason": "not_found"}
            return {"available": True, "karma": j.get("karma", 0)}
        except Exception:
            return {"available": False, "reason": "parse_error"}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "hackernews", "comments": [], "available": False,
                    "reason": v["reason"]}
        r = await self.c.fetch("https://hn.algolia.com/api/v1/search",
                               params={"tags": f"comment,author_{u}",
                                       "hitsPerPage": min(mc, 100)}, as_text=True)
        try:
            hits = json.loads(r["text"]).get("hits", [])
        except Exception:
            hits = []
        out = []
        for h in hits:
            txt = re.sub(r"<[^>]+>", "", h.get("comment_text", "") or "")
            if _is_boilerplate(txt):
                continue
            out.append({"comment_id": h.get("objectID"), "author": h.get("author"),
                        "text": txt,
                        "published_at": h.get("created_at"),
                        "platform": "hackernews"})
        return {"platform": "hackernews", "available": True, "username": u,
                "posts_scanned": 0, "comments": out}


class LemmyNative:
    def __init__(self, c, inst="lemmy.world"):
        self.c = c
        self.inst = inst.rstrip("/")

    async def validate(self, u):
        r = await self.c.fetch(f"https://{self.inst}/api/v3/user",
                               params={"username": u.lstrip("@")}, as_text=True)
        try:
            j = json.loads(r["text"])
            return {"available": True, "pid": j["person"]["id"]}
        except Exception:
            return {"available": False, "reason": "not_found"}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "lemmy", "comments": [], "available": False,
                    "reason": v["reason"]}
        r = await self.c.fetch(f"https://{self.inst}/api/v3/comment/list",
                               params={"creator_id": v["pid"], "limit": min(mc, 50)},
                               as_text=True)
        try:
            cs = json.loads(r["text"]).get("comments", [])
        except Exception:
            cs = []
        out = []
        for c in cs:
            txt = c.get("comment", {}).get("content", "")
            if _is_boilerplate(txt):
                continue
            out.append({"comment_id": c.get("comment", {}).get("id"), "author": u,
                        "text": txt,
                        "published_at": c.get("comment", {}).get("published"),
                        "platform": "lemmy"})
        return {"platform": "lemmy", "available": True, "username": u,
                "posts_scanned": 0, "comments": out}


class KbinNative:
    def __init__(self, c, inst="kbin.social"):
        self.c = c
        self.inst = inst.rstrip("/")

    async def validate(self, u):
        r = await self.c.fetch(f"https://{self.inst}/api/user/{u.lstrip('@')}",
                               as_text=True)
        try:
            return {"available": True, "uid": json.loads(r["text"])["id"]}
        except Exception:
            return {"available": False, "reason": "not_found"}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "kbin", "comments": [], "available": False,
                    "reason": v["reason"]}
        r = await self.c.fetch(f"https://{self.inst}/api/comments",
                               params={"user": v["uid"], "limit": min(mc, 50)},
                               as_text=True)
        try:
            cs = json.loads(r["text"]).get("items", [])
        except Exception:
            cs = []
        out = []
        for c in cs:
            txt = c.get("body", "")
            if _is_boilerplate(txt):
                continue
            out.append({"comment_id": c.get("id"),
                        "author": (c.get("user") or {}).get("username"),
                        "text": txt,
                        "published_at": c.get("createdAt"),
                        "platform": "kbin"})
        return {"platform": "kbin", "available": True, "username": u,
                "posts_scanned": 0, "comments": out}


class GabNative:
    def __init__(self, c):
        self.c = c

    async def validate(self, u):
        r = await self.c.fetch("https://gab.com/api/v1/accounts/search",
                               params={"q": u.lstrip("@"), "resolve": "true"},
                               as_text=True)
        try:
            accts = json.loads(r["text"])
            if not accts:
                return {"available": False, "reason": "not_found"}
            return {"available": True, "aid": accts[0]["id"]}
        except Exception:
            return {"available": False, "reason": "cloudflare_or_parse"}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "gab", "comments": [], "available": False,
                    "reason": v["reason"]}
        r = await self.c.fetch(f"https://gab.com/api/v1/accounts/{v['aid']}/statuses",
                               params={"limit": mp}, as_text=True)
        try:
            sts = json.loads(r["text"])
        except Exception:
            return {"platform": "gab", "comments": [], "available": True,
                    "reason": "statuses_failed"}
        out = []
        for st in sts[:mp]:
            r2 = await self.c.fetch(f"https://gab.com/api/v1/statuses/{st['id']}/context",
                                    as_text=True)
            if r2.get("status") != 200:
                continue
            try:
                desc = json.loads(r2["text"]).get("descendants", [])
            except Exception:
                continue
            for d in desc[:mc]:
                txt = re.sub(r"<[^>]+>", "", d.get("content", ""))
                if _is_boilerplate(txt):
                    continue
                out.append({"comment_id": d.get("id"),
                            "author": (d.get("account") or {}).get("username"),
                            "text": txt,
                            "published_at": d.get("created_at"),
                            "platform": "gab"})
        return {"platform": "gab", "available": True, "username": u,
                "posts_scanned": len(sts), "comments": out}


class TruthSocialNative:
    def __init__(self, c):
        self.c = c

    async def validate(self, u):
        r = await self.c.fetch("https://truthsocial.com/api/v1/accounts/lookup",
                               params={"acct": u.lstrip("@")}, as_text=True)
        try:
            return {"available": True, "aid": json.loads(r["text"])["id"]}
        except Exception:
            return {"available": False, "reason": "not_found"}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "truthsocial", "comments": [], "available": False,
                    "reason": v["reason"]}
        r = await self.c.fetch(f"https://truthsocial.com/api/v1/accounts/{v['aid']}/statuses",
                               params={"limit": mp}, as_text=True)
        try:
            sts = json.loads(r["text"])
        except Exception:
            return {"platform": "truthsocial", "comments": [], "available": True,
                    "reason": "statuses_failed"}
        out = []
        for st in sts[:mp]:
            r2 = await self.c.fetch(f"https://truthsocial.com/api/v1/statuses/{st['id']}/context",
                                    as_text=True)
            if r2.get("status") != 200:
                continue
            try:
                desc = json.loads(r2["text"]).get("descendants", [])
            except Exception:
                continue
            for d in desc[:mc]:
                txt = re.sub(r"<[^>]+>", "", d.get("content", ""))
                if _is_boilerplate(txt):
                    continue
                out.append({"comment_id": d.get("id"),
                            "author": (d.get("account") or {}).get("acct"),
                            "text": txt,
                            "published_at": d.get("created_at"),
                            "platform": "truthsocial"})
        return {"platform": "truthsocial", "available": True, "username": u,
                "posts_scanned": len(sts), "comments": out}


class RumbleNative:
    def __init__(self, c):
        self.c = c

    async def validate(self, u):
        r = await self.c.fetch(f"https://rumble.com/user/{u.lstrip('@')}")
        if r.get("status") != 200:
            return {"available": False, "reason": f"http_{r.get('status')}"}
        if "not found" in r.get("text", "").lower()[:2000]:
            return {"available": False, "reason": "not_found"}
        return {"available": True, "text": r["text"]}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "rumble", "comments": [], "available": False,
                    "reason": v["reason"]}
        soup = BeautifulSoup(v["text"], "lxml")
        out = []
        for a in soup.find_all("a", href=re.compile(r"^/v[\w-]+"))[:mp]:
            vu = urllib.parse.urljoin("https://rumble.com", a["href"])
            vr = await self.c.fetch(vu)
            if vr.get("status") != 200:
                continue
            vs = BeautifulSoup(vr.get("text", ""), "lxml")
            for ce in vs.select(".comment-body,.comment-text,.comment-content"):
                txt = ce.get_text(" ", strip=True)
                if _is_boilerplate(txt):
                    continue
                out.append({"comment_id": hashlib.md5(txt.encode()).hexdigest()[:12],
                            "author": None, "text": txt,
                            "published_at": None, "platform": "rumble"})
                if len(out) >= mc:
                    break
            await asyncio.sleep(0.8)
        return {"platform": "rumble", "available": True, "username": u,
                "posts_scanned": mp, "comments": out}


class BitchuteNative:
    def __init__(self, c):
        self.c = c

    async def validate(self, u):
        r = await self.c.fetch(f"https://www.bitchute.com/channel/{u.lstrip('@')}/")
        if r.get("status") != 200:
            return {"available": False, "reason": f"http_{r.get('status')}"}
        if "not found" in r.get("text", "").lower()[:2000]:
            return {"available": False, "reason": "not_found"}
        return {"available": True, "text": r["text"]}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "bitchute", "comments": [], "available": False,
                    "reason": v["reason"]}
        out = []
        for x in re.findall(r'"comment":"([^"]{20,300})"', v["text"]):
            if _is_boilerplate(x):
                continue
            out.append({"comment_id": hashlib.md5(x.encode()).hexdigest()[:12],
                        "author": None, "text": x,
                        "published_at": None, "platform": "bitchute"})
            if len(out) >= mc:
                break
        return {"platform": "bitchute", "available": True, "username": u,
                "posts_scanned": 0, "comments": out}


class DailymotionNative:
    def __init__(self, c):
        self.c = c

    async def validate(self, u):
        r = await self.c.fetch("https://api.dailymotion.com/videos",
                               params={"search": u, "limit": 1}, as_text=True)
        try:
            total = json.loads(r["text"]).get("total", 0)
            if total == 0:
                return {"available": False, "reason": "no_videos"}
            return {"available": True}
        except Exception:
            return {"available": False, "reason": "parse_error"}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "dailymotion", "comments": [], "available": False,
                    "reason": v["reason"]}
        r = await self.c.fetch("https://api.dailymotion.com/videos",
                               params={"search": u, "limit": mp, "fields": "id,title"},
                               as_text=True)
        try:
            vids = json.loads(r["text"]).get("list", [])
        except Exception:
            vids = []
        out = []
        for vid in vids[:mp]:
            r2 = await self.c.fetch(f"https://api.dailymotion.com/video/{vid['id']}/comments",
                                    params={"limit": mc}, as_text=True)
            try:
                for c in json.loads(r2["text"]).get("list", []):
                    txt = c.get("message", "")
                    if _is_boilerplate(txt):
                        continue
                    out.append({"comment_id": c.get("id"), "author": c.get("username"),
                                "text": txt,
                                "published_at": c.get("created_time"),
                                "platform": "dailymotion"})
            except Exception:
                pass
        return {"platform": "dailymotion", "available": True, "username": u,
                "posts_scanned": len(vids), "comments": out}


class VimeoNative:
    def __init__(self, c):
        self.c = c

    async def validate(self, u):
        r = await self.c.fetch(f"https://vimeo.com/{u.lstrip('@')}")
        if r.get("status") != 200:
            return {"available": False, "reason": f"http_{r.get('status')}"}
        return {"available": True, "text": r["text"]}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "vimeo", "comments": [], "available": False,
                    "reason": v["reason"]}
        soup = BeautifulSoup(v["text"], "lxml")
        out = []
        for a in soup.find_all("a", href=re.compile(r"vimeo\.com/\d+"))[:mp]:
            vr = await self.c.fetch(a["href"])
            if vr.get("status") != 200:
                continue
            m = re.search(r'"comment_count":(\d+)', vr.get("text", ""))
            if m and int(m.group(1)) > 0:
                vm = re.search(r"vimeo\.com/(\d+)", a["href"])
                if not vm:
                    continue
                vid = vm.group(1)
                cr = await self.c.fetch(f"https://vimeo.com/api/v2/video/{vid}/comments.json",
                                        as_text=True)
                try:
                    for c in json.loads(cr["text"]):
                        txt = c.get("text", "")
                        if _is_boilerplate(txt):
                            continue
                        out.append({"comment_id": c.get("id"), "author": c.get("author"),
                                    "text": txt,
                                    "published_at": c.get("created_on"),
                                    "platform": "vimeo"})
                except Exception:
                    pass
            if len(out) >= mc:
                break
        return {"platform": "vimeo", "available": True, "username": u,
                "posts_scanned": mp, "comments": out}


class SteamNative:
    def __init__(self, c):
        self.c = c

    async def validate(self, u):
        r = await self.c.fetch(f"https://steamcommunity.com/id/{u.lstrip('@')}/")
        if r.get("status") != 200:
            return {"available": False, "reason": f"http_{r.get('status')}"}
        if "The specified profile could not be found" in r.get("text", ""):
            return {"available": False, "reason": "not_found"}
        return {"available": True, "text": r["text"]}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "steam", "comments": [], "available": False,
                    "reason": v["reason"]}
        soup = BeautifulSoup(v["text"], "lxml")
        out = []
        for ce in soup.select(".commentthread_comment_text,.comment_text"):
            txt = ce.get_text(" ", strip=True)
            if _is_boilerplate(txt):
                continue
            out.append({"comment_id": hashlib.md5(txt.encode()).hexdigest()[:12],
                        "author": None, "text": txt,
                        "published_at": None, "platform": "steam"})
        return {"platform": "steam", "available": True, "username": u,
                "posts_scanned": 1, "comments": out[:mc]}


class GitHubNative:
    def __init__(self, c):
        self.c = c

    async def validate(self, u):
        r = await self.c.fetch(f"https://api.github.com/users/{u.lstrip('@')}",
                               as_text=True,
                               headers={"Accept": "application/vnd.github+json"})
        if r.get("status") != 200:
            return {"available": False, "reason": f"http_{r.get('status')}"}
        return {"available": True}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "github", "comments": [], "available": False,
                    "reason": v["reason"]}
        r = await self.c.fetch(f"https://api.github.com/users/{u.lstrip('@')}/events/public",
                               params={"per_page": min(mp, 100)},
                               as_text=True,
                               headers={"Accept": "application/vnd.github+json"})
        try:
            ev = json.loads(r["text"])
        except Exception:
            ev = []
        out = []
        for e in ev:
            if e.get("type") == "IssueCommentEvent":
                p = e.get("payload", {})
                c = p.get("comment", {})
                txt = c.get("body", "")
                if _is_boilerplate(txt):
                    continue
                out.append({"comment_id": str(c.get("id")),
                            "author": (c.get("user") or {}).get("login"),
                            "text": txt,
                            "published_at": c.get("created_at"),
                            "platform": "github"})
                if len(out) >= mc:
                    break
        return {"platform": "github", "available": True, "username": u,
                "posts_scanned": len(ev), "comments": out}


class GitLabNative:
    def __init__(self, c):
        self.c = c

    async def validate(self, u):
        r = await self.c.fetch("https://gitlab.com/api/v4/users",
                               params={"username": u.lstrip("@")}, as_text=True)
        try:
            users = json.loads(r["text"])
            if not users:
                return {"available": False, "reason": "not_found"}
            return {"available": True, "uid": users[0]["id"]}
        except Exception:
            return {"available": False, "reason": "parse_error"}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "gitlab", "comments": [], "available": False,
                    "reason": v["reason"]}
        r = await self.c.fetch(f"https://gitlab.com/api/v4/users/{v['uid']}/events",
                               params={"per_page": min(mp, 100)}, as_text=True)
        try:
            ev = json.loads(r["text"])
        except Exception:
            ev = []
        return {"platform": "gitlab", "available": True, "username": u,
                "posts_scanned": len(ev),
                "comments": [{"comment_id": str(e.get("id")), "author": u,
                              "text": json.dumps(e.get("push_data", {})),
                              "published_at": e.get("created_at"),
                              "platform": "gitlab"}
                             for e in ev if e.get("action_name") == "commented on"][:mc]}


class StackOverflowNative:
    def __init__(self, c):
        self.c = c

    async def validate(self, u):
        r = await self.c.fetch("https://api.stackexchange.com/2.3/users",
                               params={"inname": u, "site": "stackoverflow"}, as_text=True)
        try:
            items = json.loads(r["text"]).get("items", [])
            for it in items:
                if it.get("display_name", "").lower() == u.lower():
                    return {"available": True, "uid": it["user_id"]}
            return {"available": False, "reason": "exact_match_missing"}
        except Exception:
            return {"available": False, "reason": "parse_error"}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "stackoverflow", "comments": [], "available": False,
                    "reason": v["reason"]}
        r = await self.c.fetch(f"https://api.stackexchange.com/2.3/users/{v['uid']}/comments",
                               params={"site": "stackoverflow", "pagesize": min(mc, 100)},
                               as_text=True)
        try:
            items = json.loads(r["text"]).get("items", [])
        except Exception:
            items = []
        out = []
        for i in items:
            txt = re.sub(r"<[^>]+>", "", i.get("body", ""))
            if _is_boilerplate(txt):
                continue
            out.append({"comment_id": str(i.get("comment_id")),
                        "author": (i.get("owner") or {}).get("display_name"),
                        "text": txt,
                        "published_at": i.get("creation_date"),
                        "platform": "stackoverflow"})
        return {"platform": "stackoverflow", "available": True, "username": u,
                "posts_scanned": 0, "comments": out}


class QuoraNative:
    def __init__(self, c):
        self.c = c

    async def validate(self, u):
        r = await self.c.fetch(f"https://www.quora.com/profile/{u.lstrip('@')}")
        if r.get("status") != 200:
            return {"available": False, "reason": f"http_{r.get('status')}"}
        if "Page Not Found" in r.get("text", "")[:2000]:
            return {"available": False, "reason": "not_found"}
        return {"available": True, "text": r["text"]}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "quora", "comments": [], "available": False,
                    "reason": v["reason"]}
        soup = BeautifulSoup(v["text"], "lxml")
        out = []
        for ce in soup.select(".q-text.qu-wordBreak--break-word,.ui_qtext_para"):
            txt = ce.get_text(" ", strip=True)
            if _is_boilerplate(txt) or len(txt) < 20:
                continue
            out.append({"comment_id": hashlib.md5(txt.encode()).hexdigest()[:12],
                        "author": u, "text": txt,
                        "published_at": None, "platform": "quora"})
            if len(out) >= mc:
                break
        return {"platform": "quora", "available": True, "username": u,
                "posts_scanned": 1, "comments": out}


class MediumNative:
    def __init__(self, c):
        self.c = c

    async def validate(self, u):
        r = await self.c.fetch(f"https://medium.com/@{u.lstrip('@')}")
        if r.get("status") != 200:
            return {"available": False, "reason": f"http_{r.get('status')}"}
        return {"available": True, "text": r["text"]}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "medium", "comments": [], "available": False,
                    "reason": v["reason"]}
        soup = BeautifulSoup(v["text"], "lxml")
        out = []
        for a in soup.find_all("a", href=re.compile(r"medium\.com/@[^/]+/[\w-]+"))[:mp]:
            ar = await self.c.fetch(a["href"])
            if ar.get("status") != 200:
                continue
            m = re.search(r'"responses":(\[.+?\])', ar.get("text", ""), re.S)
            if not m:
                continue
            try:
                responses = json.loads(m.group(1))
                for r_ in responses[:mc]:
                    txt = r_.get("text", "") or ""
                    if _is_boilerplate(txt):
                        continue
                    out.append({"comment_id": hashlib.md5(json.dumps(r_).encode()).hexdigest()[:12],
                                "author": None, "text": txt,
                                "published_at": None, "platform": "medium"})
            except Exception:
                pass
        return {"platform": "medium", "available": True, "username": u,
                "posts_scanned": mp, "comments": out}


class DevToNative:
    def __init__(self, c):
        self.c = c

    async def validate(self, u):
        r = await self.c.fetch("https://dev.to/api/users/by_username",
                               params={"url": u.lstrip("@")}, as_text=True)
        if r.get("status") != 200:
            return {"available": False, "reason": f"http_{r.get('status')}"}
        return {"available": True}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "devto", "comments": [], "available": False,
                    "reason": v["reason"]}
        r = await self.c.fetch("https://dev.to/api/articles",
                               params={"username": u.lstrip("@"), "per_page": mp},
                               as_text=True)
        try:
            arts = json.loads(r["text"])
        except Exception:
            arts = []
        out = []
        for a in arts[:mp]:
            r2 = await self.c.fetch("https://dev.to/api/comments",
                                    params={"a_id": a.get("id")}, as_text=True)
            try:
                for c in json.loads(r2["text"]):
                    txt = re.sub(r"<[^>]+>", "", c.get("body_html", ""))
                    if _is_boilerplate(txt):
                        continue
                    out.append({"comment_id": str(c.get("id_code")),
                                "author": (c.get("user") or {}).get("username"),
                                "text": txt,
                                "published_at": c.get("created_at"),
                                "platform": "devto"})
            except Exception:
                pass
            if len(out) >= mc:
                break
        return {"platform": "devto", "available": True, "username": u,
                "posts_scanned": len(arts), "comments": out}


class HashnodeNative:
    def __init__(self, c):
        self.c = c

    async def validate(self, u):
        r = await self.c.fetch(f"https://hashnode.com/@{u.lstrip('@')}")
        if r.get("status") != 200:
            return {"available": False, "reason": f"http_{r.get('status')}"}
        return {"available": True, "text": r["text"]}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "hashnode", "comments": [], "available": False,
                    "reason": v["reason"]}
        soup = BeautifulSoup(v["text"], "lxml")
        out = []
        for ce in soup.select(".comment-card,.comment-content"):
            txt = ce.get_text(" ", strip=True)
            if _is_boilerplate(txt):
                continue
            out.append({"comment_id": hashlib.md5(txt.encode()).hexdigest()[:12],
                        "author": None, "text": txt,
                        "published_at": None, "platform": "hashnode"})
            if len(out) >= mc:
                break
        return {"platform": "hashnode", "available": True, "username": u,
                "posts_scanned": 1, "comments": out}


class SubstackNative:
    def __init__(self, c):
        self.c = c

    async def validate(self, u):
        sub = u.lstrip("@")
        r = await self.c.fetch(f"https://{sub}.substack.com/api/v1/posts",
                               params={"limit": 1}, as_text=True)
        if r.get("status") != 200:
            return {"available": False, "reason": f"http_{r.get('status')}"}
        return {"available": True}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "substack", "comments": [], "available": False,
                    "reason": v["reason"]}
        sub = u.lstrip("@")
        r = await self.c.fetch(f"https://{sub}.substack.com/api/v1/posts",
                               params={"limit": mp}, as_text=True)
        try:
            posts = json.loads(r["text"])
        except Exception:
            posts = []
        out = []
        for p in posts[:mp]:
            r2 = await self.c.fetch(f"https://{sub}.substack.com/api/v1/posts/{p.get('id')}/comments",
                                    as_text=True)
            try:
                for c in json.loads(r2["text"]):
                    txt = c.get("body", "")
                    if _is_boilerplate(txt):
                        continue
                    out.append({"comment_id": str(c.get("id")),
                                "author": (c.get("commenter") or {}).get("name"),
                                "text": txt,
                                "published_at": c.get("created_at"),
                                "platform": "substack"})
            except Exception:
                pass
            if len(out) >= mc:
                break
        return {"platform": "substack", "available": True, "username": sub,
                "posts_scanned": len(posts), "comments": out}


class WordPressNative:
    def __init__(self, c):
        self.c = c

    async def validate(self, domain):
        base = domain if domain.startswith("http") else f"https://{domain}"
        r = await self.c.fetch(f"{base.rstrip('/')}/wp-json/wp/v2/comments",
                               params={"per_page": 1}, as_text=True)
        if r.get("status") != 200:
            return {"available": False, "reason": "wp_api_missing"}
        try:
            data = json.loads(r["text"])
            if not isinstance(data, list):
                return {"available": False, "reason": "not_list"}
            return {"available": True, "base": base}
        except Exception:
            return {"available": False, "reason": "parse_error"}

    async def scrape(self, domain, mp=10, mc=200):
        v = await self.validate(domain)
        if not v["available"]:
            return {"platform": "wordpress", "comments": [], "available": False,
                    "reason": v["reason"]}
        r = await self.c.fetch(f"{v['base'].rstrip('/')}/wp-json/wp/v2/comments",
                               params={"per_page": min(mc, 100)}, as_text=True)
        try:
            data = json.loads(r["text"])
        except Exception:
            data = []
        out = []
        for c in data:
            txt = BeautifulSoup(c.get("content", {}).get("rendered", ""),
                                "lxml").get_text(" ", strip=True)
            if _is_boilerplate(txt):
                continue
            out.append({"comment_id": str(c.get("id")),
                        "author": c.get("author_name"),
                        "text": txt,
                        "published_at": c.get("date"),
                        "platform": "wordpress"})
        return {"platform": "wordpress", "available": True, "username": domain,
                "posts_scanned": 0, "comments": out}


class BloggerNative:
    def __init__(self, c):
        self.c = c

    async def validate(self, domain):
        base = domain if domain.startswith("http") else f"https://{domain}"
        r = await self.c.fetch(f"{base}/feeds/comments/default",
                               params={"alt": "json", "max-results": 1}, as_text=True)
        if r.get("status") != 200:
            return {"available": False, "reason": "feed_missing"}
        return {"available": True, "base": base}

    async def scrape(self, domain, mp=10, mc=200):
        v = await self.validate(domain)
        if not v["available"]:
            return {"platform": "blogger", "comments": [], "available": False,
                    "reason": v["reason"]}
        r = await self.c.fetch(f"{v['base']}/feeds/comments/default",
                               params={"alt": "json", "max-results": min(mc, 150)},
                               as_text=True)
        try:
            d = json.loads(r["text"].replace("//", "", 1))
            entries = d.get("feed", {}).get("entry", [])
        except Exception:
            entries = []
        out = []
        for e in entries:
            txt = re.sub(r"<[^>]+>", "", (e.get("content") or {}).get("$t", ""))
            if _is_boilerplate(txt):
                continue
            out.append({"comment_id": e.get("id", {}).get("$t"),
                        "author": (e.get("author") or [{}])[0].get("name", {}).get("$t"),
                        "text": txt,
                        "published_at": (e.get("published") or {}).get("$t"),
                        "platform": "blogger"})
        return {"platform": "blogger", "available": True, "username": domain,
                "posts_scanned": 0, "comments": out}


class TumblrNative:
    def __init__(self, c):
        self.c = c

    async def validate(self, u):
        r = await self.c.fetch(f"https://{u.lstrip('@')}.tumblr.com/api/read/json",
                               params={"num": 1}, as_text=True)
        if "tumblr_api_read" not in r.get("text", ""):
            return {"available": False, "reason": "not_found"}
        return {"available": True}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "tumblr", "comments": [], "available": False,
                    "reason": v["reason"]}
        r = await self.c.fetch(f"https://{u.lstrip('@')}.tumblr.com/api/read/json",
                               params={"num": mp}, as_text=True)
        try:
            raw = re.search(r"var tumblr_api_read = ({.+});", r["text"], re.S).group(1)
            data = json.loads(raw)
        except Exception:
            data = {}
        out = []
        for p in data.get("posts", [])[:mp]:
            for k in ("reblog", "reply"):
                if p.get(k):
                    txt = p[k]
                    if _is_boilerplate(txt):
                        continue
                    out.append({"comment_id": f"{p['id']}_{k}", "author": None,
                                "text": txt, "published_at": p.get("date"),
                                "platform": "tumblr"})
        return {"platform": "tumblr", "available": True, "username": u,
                "posts_scanned": mp, "comments": out[:mc]}


class FlickrNative:
    def __init__(self, c):
        self.c = c

    async def validate(self, u):
        r = await self.c.fetch(f"https://www.flickr.com/people/{u.lstrip('@')}")
        if r.get("status") != 200:
            return {"available": False, "reason": f"http_{r.get('status')}"}
        return {"available": True, "text": r["text"]}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "flickr", "comments": [], "available": False,
                    "reason": v["reason"]}
        soup = BeautifulSoup(v["text"], "lxml")
        out = []
        for ce in soup.select(".comment,.comment-text"):
            txt = ce.get_text(" ", strip=True)
            if _is_boilerplate(txt):
                continue
            out.append({"comment_id": hashlib.md5(txt.encode()).hexdigest()[:12],
                        "author": None, "text": txt,
                        "published_at": None, "platform": "flickr"})
        return {"platform": "flickr", "available": True, "username": u,
                "posts_scanned": 1, "comments": out[:mc]}


class SoundCloudNative:
    def __init__(self, c):
        self.c = c

    async def validate(self, u):
        r = await self.c.fetch(f"https://soundcloud.com/{u.lstrip('@')}")
        if r.get("status") != 200:
            return {"available": False, "reason": f"http_{r.get('status')}"}
        return {"available": True, "text": r["text"]}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "soundcloud", "comments": [], "available": False,
                    "reason": v["reason"]}
        soup = BeautifulSoup(v["text"], "lxml")
        out = []
        for a in soup.find_all("a", href=re.compile(rf"^{re.escape(u)}/[\w-]+$"))[:mp]:
            tr = await self.c.fetch(f"https://soundcloud.com{a['href']}")
            if tr.get("status") != 200:
                continue
            for ce in BeautifulSoup(tr["text"], "lxml").select(".commentBody,.comment__body"):
                txt = ce.get_text(" ", strip=True)
                if _is_boilerplate(txt):
                    continue
                out.append({"comment_id": hashlib.md5(txt.encode()).hexdigest()[:12],
                            "author": None, "text": txt,
                            "published_at": None, "platform": "soundcloud"})
            if len(out) >= mc:
                break
        return {"platform": "soundcloud", "available": True, "username": u,
                "posts_scanned": mp, "comments": out}


class BandcampNative:
    def __init__(self, c):
        self.c = c

    async def validate(self, u):
        r = await self.c.fetch(f"https://bandcamp.com/{u.lstrip('@')}")
        if r.get("status") != 200:
            return {"available": False, "reason": f"http_{r.get('status')}"}
        return {"available": True, "text": r["text"]}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "bandcamp", "comments": [], "available": False,
                    "reason": v["reason"]}
        soup = BeautifulSoup(v["text"], "lxml")
        out = []
        for a in soup.find_all("a", href=re.compile(r"bandcamp\.com/track/"))[:mp]:
            tr = await self.c.fetch(a["href"])
            if tr.get("status") != 200:
                continue
            for ce in BeautifulSoup(tr["text"], "lxml").select(".tralbumData"):
                txt = ce.get_text(" ", strip=True)
                if _is_boilerplate(txt):
                    continue
                out.append({"comment_id": hashlib.md5(txt.encode()).hexdigest()[:12],
                            "author": None, "text": txt,
                            "published_at": None, "platform": "bandcamp"})
        return {"platform": "bandcamp", "available": True, "username": u,
                "posts_scanned": mp, "comments": out}


class MixcloudNative:
    def __init__(self, c):
        self.c = c

    async def validate(self, u):
        r = await self.c.fetch(f"https://www.mixcloud.com/{u.lstrip('@')}/")
        if r.get("status") != 200:
            return {"available": False, "reason": f"http_{r.get('status')}"}
        return {"available": True, "text": r["text"]}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "mixcloud", "comments": [], "available": False,
                    "reason": v["reason"]}
        soup = BeautifulSoup(v["text"], "lxml")
        out = []
        for ce in soup.select(".comment-text,.comment-body"):
            txt = ce.get_text(" ", strip=True)
            if _is_boilerplate(txt):
                continue
            out.append({"comment_id": hashlib.md5(txt.encode()).hexdigest()[:12],
                        "author": None, "text": txt,
                        "published_at": None, "platform": "mixcloud"})
            if len(out) >= mc:
                break
        return {"platform": "mixcloud", "available": True, "username": u,
                "posts_scanned": 1, "comments": out}


class NineGagNative:
    def __init__(self, c):
        self.c = c

    async def validate(self, u):
        r = await self.c.fetch(f"https://9gag.com/u/{u.lstrip('@')}")
        if r.get("status") != 200:
            return {"available": False, "reason": f"http_{r.get('status')}"}
        return {"available": True, "text": r["text"]}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "9gag", "comments": [], "available": False,
                    "reason": v["reason"]}
        soup = BeautifulSoup(v["text"], "lxml")
        out = []
        for ce in soup.select(".comment,.comment-content"):
            txt = ce.get_text(" ", strip=True)
            if _is_boilerplate(txt):
                continue
            out.append({"comment_id": hashlib.md5(txt.encode()).hexdigest()[:12],
                        "author": None, "text": txt,
                        "published_at": None, "platform": "9gag"})
        return {"platform": "9gag", "available": True, "username": u,
                "posts_scanned": 1, "comments": out[:mc]}


class ImgurNative:
    def __init__(self, c):
        self.c = c

    async def validate(self, u):
        r = await self.c.fetch(f"https://imgur.com/user/{u.lstrip('@')}/comments")
        if r.get("status") != 200:
            return {"available": False, "reason": f"http_{r.get('status')}"}
        return {"available": True, "text": r["text"]}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "imgur", "comments": [], "available": False,
                    "reason": v["reason"]}
        soup = BeautifulSoup(v["text"], "lxml")
        out = []
        for ce in soup.select(".comment,.PostCommentList-item,.comment-body"):
            txt = ce.get_text(" ", strip=True)
            if _is_boilerplate(txt):
                continue
            out.append({"comment_id": hashlib.md5(txt.encode()).hexdigest()[:12],
                        "author": None, "text": txt,
                        "published_at": None, "platform": "imgur"})
            if len(out) >= mc:
                break
        return {"platform": "imgur", "available": True, "username": u,
                "posts_scanned": 1, "comments": out}


class NewgroundsNative:
    def __init__(self, c):
        self.c = c

    async def validate(self, u):
        r = await self.c.fetch(f"https://{u.lstrip('@')}.newgrounds.com/")
        if r.get("status") != 200:
            return {"available": False, "reason": f"http_{r.get('status')}"}
        return {"available": True, "text": r["text"]}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "newgrounds", "comments": [], "available": False,
                    "reason": v["reason"]}
        soup = BeautifulSoup(v["text"], "lxml")
        out = []
        for ce in soup.select(".comment,.comment-body"):
            txt = ce.get_text(" ", strip=True)
            if _is_boilerplate(txt):
                continue
            out.append({"comment_id": hashlib.md5(txt.encode()).hexdigest()[:12],
                        "author": None, "text": txt,
                        "published_at": None, "platform": "newgrounds"})
        return {"platform": "newgrounds", "available": True, "username": u,
                "posts_scanned": 1, "comments": out[:mc]}


class RentryNative:
    def __init__(self, c):
        self.c = c

    async def validate(self, u):
        r = await self.c.fetch(f"https://rentry.co/{u.lstrip('@')}")
        if r.get("status") != 200:
            return {"available": False, "reason": f"http_{r.get('status')}"}
        return {"available": True, "text": r["text"]}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "rentry", "comments": [], "available": False,
                    "reason": v["reason"]}
        txt = BeautifulSoup(v["text"], "lxml").get_text(" ", strip=True)
        if _is_boilerplate(txt):
            return {"platform": "rentry", "comments": [], "available": True,
                    "posts_scanned": 1, "reason": "no_text"}
        return {"platform": "rentry", "available": True, "username": u,
                "posts_scanned": 1,
                "comments": [{"comment_id": "page", "author": None,
                              "text": txt[:2000],
                              "published_at": None, "platform": "rentry"}]}


class ArchiveNative:
    def __init__(self, c):
        self.c = c

    async def scrape(self, domain, mp=10, mc=200):
        r = await self.c.fetch("https://web.archive.org/cdx/search/cdx",
                               params={"url": domain, "output": "json",
                                       "limit": mp, "filter": "statuscode:200"},
                               as_text=True)
        try:
            rows = json.loads(r["text"])[1:]
        except Exception:
            rows = []
        return {"platform": "archive", "comments": [],
                "available": bool(rows),
                "reason": f"{len(rows)} snapshots",
                "snapshots": rows[:10]}


class OdyseeNative:
    def __init__(self, c):
        self.c = c

    async def validate(self, u):
        r = await self.c.fetch("https://api.na-backend.odysee.com/api/v1/proxy",
                               method="POST",
                               json_body={"method": "resolve",
                                          "params": {"urls": [f"lbry://@{u.lstrip('@')}"]}},
                               headers={"Content-Type": "application/json"})
        try:
            j = json.loads(r["text"])
            if j.get("result", {}).get(f"lbry://@{u.lstrip('@')}"):
                return {"available": True}
        except Exception:
            pass
        return {"available": False, "reason": "channel_not_resolved"}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": "odysee", "comments": [], "available": False,
                    "reason": v["reason"]}
        return {"platform": "odysee", "available": True, "username": u,
                "posts_scanned": 0, "comments": [],
                "reason": "channel_resolved_but_comments_api_requires_per_claim_resolve"}


class GenericProfile:
    def __init__(self, c, name, profile_url, positive=None, negative=None,
                 comment_selectors=None, extra_headers=None):
        self.c = c
        self.name = name
        self.profile_url = profile_url
        self.positive = positive or []
        self.negative = negative or []
        self.comment_selectors = comment_selectors or [
            ".comment", ".comment-body", "[class*='comment']",
            "[itemprop='comment']"]
        self.extra_headers = extra_headers or {}

    async def validate(self, u):
        url = self.profile_url.format(u=u.lstrip("@"))
        r = await self.c.fetch(url, headers=self.extra_headers)
        if r.get("status") != 200:
            return {"available": False, "reason": f"http_{r.get('status')}", "url": url}
        txt = r.get("text", "")
        low = txt.lower()[:5000]
        for n in self.negative:
            if n.lower() in low:
                return {"available": False, "reason": f"negative:{n}", "url": url}
        if self.positive:
            if not any(p.lower() in low for p in self.positive):
                return {"available": False, "reason": "positive_marker_missing", "url": url}
        return {"available": True, "text": txt, "url": url}

    async def scrape(self, u, mp=10, mc=200):
        v = await self.validate(u)
        if not v["available"]:
            return {"platform": self.name, "comments": [], "available": False,
                    "reason": v["reason"]}
        soup = BeautifulSoup(v["text"], "lxml")
        out = []
        seen = set()
        for sel in self.comment_selectors:
            try:
                for el in soup.select(sel):
                    txt = el.get_text(" ", strip=True)[:2000]
                    if _is_boilerplate(txt):
                        continue
                    key = hashlib.md5(txt.encode()).hexdigest()[:10]
                    if key in seen:
                        continue
                    seen.add(key)
                    a = el.find(["a", "span"], class_=re.compile(r"author|user|name", re.I))
                    out.append({"comment_id": key,
                                "author": a.get_text(strip=True)[:60] if a else None,
                                "text": txt, "published_at": None,
                                "url": v["url"], "platform": self.name})
                    if len(out) >= mc:
                        break
            except Exception:
                continue
        return {"platform": self.name, "available": True, "username": u,
                "posts_scanned": 1, "comments": out}


def _build_extra_platforms(c, opts):
    return [
        GenericProfile(c, "vk", "https://vk.com/{u}",
                       negative=["page not found", "not found", "страница не найдена"]),
        GenericProfile(c, "odnoklassniki", "https://ok.ru/{u}",
                       negative=["not found", "не найдено"]),
        GenericProfile(c, "weibo", "https://weibo.com/u/{u}",
                       negative=["页面没有找到", "not found", "抱歉"]),
        GenericProfile(c, "douyin", "https://www.douyin.com/user/{u}",
                       negative=["not found", "找不到"]),
        GenericProfile(c, "kuaishou", "https://www.kuaishou.com/profile/{u}",
                       negative=["not found", "找不到"]),
        GenericProfile(c, "bilibili", "https://space.bilibili.com/{u}",
                       negative=["404", "页面不存在"]),
        GenericProfile(c, "zhihu", "https://www.zhihu.com/people/{u}",
                       negative=["404", "页面未找到"]),
        GenericProfile(c, "snapchat", "https://www.snapchat.com/add/{u}",
                       negative=["this content could not be found"]),
        GenericProfile(c, "clubhouse", "https://www.clubhouse.com/@{u}",
                       negative=["not found"]),
        GenericProfile(c, "vsco", "https://vsco.co/{u}/gallery",
                       negative=["page not found"]),
        GenericProfile(c, "mewe", "https://mewe.com/i/{u}",
                       negative=["not found"]),
        GenericProfile(c, "parler", "https://parler.com/{u}",
                       negative=["not found"]),
        GenericProfile(c, "gettr", "https://gettr.com/user/{u}",
                       negative=["not found"]),
        GenericProfile(c, "patreon", "https://www.patreon.com/{u}",
                       negative=["page not found"]),
        GenericProfile(c, "buymeacoffee", "https://www.buymeacoffee.com/{u}",
                       negative=["not found"]),
        GenericProfile(c, "ko-fi", "https://ko-fi.com/{u}",
                       negative=["not found"]),
        GenericProfile(c, "gofundme", "https://www.gofundme.com/f/{u}",
                       negative=["not found"]),
        GenericProfile(c, "kickstarter", "https://www.kickstarter.com/profile/{u}",
                       negative=["not found"]),
        GenericProfile(c, "indiegogo", "https://www.indiegogo.com/individuals/{u}",
                       negative=["not found"]),
        GenericProfile(c, "producthunt", "https://www.producthunt.com/@{u}",
                       negative=["404"]),
        GenericProfile(c, "behance", "https://www.behance.net/{u}",
                       negative=["not found"]),
        GenericProfile(c, "dribbble", "https://dribbble.com/{u}",
                       negative=["not found"]),
        GenericProfile(c, "deviantart", "https://www.deviantart.com/{u}",
                       negative=["not found"]),
        GenericProfile(c, "artstation", "https://www.artstation.com/{u}",
                       negative=["not found"]),
        GenericProfile(c, "500px", "https://500px.com/p/{u}",
                       negative=["not found"]),
        GenericProfile(c, "unsplash", "https://unsplash.com/@{u}",
                       negative=["not found"]),
        GenericProfile(c, "pexels", "https://www.pexels.com/@{u}",
                       negative=["not found"]),
        GenericProfile(c, "youtube_music", "https://music.youtube.com/@{u}",
                       negative=["not found"]),
        GenericProfile(c, "spotify", "https://open.spotify.com/user/{u}",
                       negative=["not found"]),
        GenericProfile(c, "deezer", "https://www.deezer.com/profile/{u}",
                       negative=["not found"]),
        GenericProfile(c, "tidal", "https://tidal.com/@{u}",
                       negative=["not found"]),
        GenericProfile(c, "audiomack", "https://audiomack.com/{u}",
                       negative=["not found"]),
        GenericProfile(c, "reverbnation", "https://www.reverbnation.com/{u}",
                       negative=["not found"]),
        GenericProfile(c, "lastfm", "https://www.last.fm/user/{u}",
                       negative=["not found"]),
        GenericProfile(c, "discogs", "https://www.discogs.com/user/{u}",
                       negative=["not found"]),
        GenericProfile(c, "letterboxd", "https://letterboxd.com/{u}/",
                       negative=["not found"]),
        GenericProfile(c, "goodreads", "https://www.goodreads.com/{u}",
                       negative=["not found"]),
        GenericProfile(c, "wattpad", "https://www.wattpad.com/user/{u}",
                       negative=["not found"]),
        GenericProfile(c, "archiveofourown", "https://archiveofourown.org/users/{u}",
                       negative=["not found"]),
        GenericProfile(c, "fanfiction", "https://www.fanfiction.net/u/{u}",
                       negative=["not found"]),
        GenericProfile(c, "royalroad", "https://www.royalroad.com/profile/{u}",
                       negative=["not found"]),
        GenericProfile(c, "instructables", "https://www.instructables.com/member/{u}/",
                       negative=["not found"]),
        GenericProfile(c, "hackaday", "https://hackaday.io/{u}",
                       negative=["not found"]),
        GenericProfile(c, "hackerone", "https://hackerone.com/{u}",
                       negative=["not found"]),
        GenericProfile(c, "bugcrowd", "https://bugcrowd.com/{u}",
                       negative=["not found"]),
        GenericProfile(c, "keybase", "https://keybase.io/{u}",
                       negative=["not found"]),
        GenericProfile(c, "aboutme", "https://about.me/{u}",
                       negative=["not found"]),
        GenericProfile(c, "gravatar", "https://gravatar.com/{u}",
                       negative=["not found"]),
        GenericProfile(c, "bitbucket", "https://bitbucket.org/{u}/",
                       negative=["not found"]),
        GenericProfile(c, "codeberg", "https://codeberg.org/{u}",
                       negative=["not found"]),
        GenericProfile(c, "sourcehut", "https://sr.ht/~{u}/",
                       negative=["not found"]),
        GenericProfile(c, "replit", "https://replit.com/@{u}",
                       negative=["not found"]),
        GenericProfile(c, "codepen", "https://codepen.io/{u}",
                       negative=["not found"]),
        GenericProfile(c, "jsfiddle", "https://jsfiddle.net/user/{u}/",
                       negative=["not found"]),
        GenericProfile(c, "leetcode", "https://leetcode.com/{u}/",
                       negative=["not found"]),
        GenericProfile(c, "hackerrank", "https://www.hackerrank.com/{u}",
                       negative=["not found"]),
        GenericProfile(c, "exercism", "https://exercism.org/profiles/{u}",
                       negative=["not found"]),
        GenericProfile(c, "codewars", "https://www.codewars.com/users/{u}",
                       negative=["not found"]),
        GenericProfile(c, "kaggle", "https://www.kaggle.com/{u}",
                       negative=["not found"]),
        GenericProfile(c, "huggingface", "https://huggingface.co/{u}",
                       negative=["not found"]),
        GenericProfile(c, "openstreetmap", "https://www.openstreetmap.org/user/{u}",
                       negative=["not found"]),
        GenericProfile(c, "wikimedia", "https://meta.wikimedia.org/wiki/User:{u}",
                       negative=["there is currently no text in this page"]),
        GenericProfile(c, "boardgamegeek", "https://boardgamegeek.com/user/{u}",
                       negative=["not found"]),
        GenericProfile(c, "backloggd", "https://backloggd.com/u/{u}/",
                       negative=["not found"]),
        GenericProfile(c, "myanimelist", "https://myanimelist.net/profile/{u}",
                       negative=["not found"]),
        GenericProfile(c, "anilist", "https://anilist.co/user/{u}/",
                       negative=["not found"]),
        GenericProfile(c, "trakt", "https://trakt.tv/users/{u}",
                       negative=["not found"]),
        GenericProfile(c, "imdb", "https://www.imdb.com/user/{u}/",
                       negative=["not found"]),
        GenericProfile(c, "twitch_social", "https://www.twitch.tv/{u}",
                       negative=["not found"]),
        GenericProfile(c, "dlive", "https://dlive.tv/{u}",
                       negative=["not found"]),
        GenericProfile(c, "trovo", "https://trovo.live/{u}",
                       negative=["not found"]),
        GenericProfile(c, "vk_video", "https://vk.com/video/@{u}",
                       negative=["not found"]),
        GenericProfile(c, "caffeine", "https://www.caffeine.tv/{u}",
                       negative=["not found"]),
        GenericProfile(c, "periscope", "https://www.pscp.tv/{u}",
                       negative=["not found"]),
        GenericProfile(c, "younow", "https://www.younow.com/{u}",
                       negative=["not found"]),
        GenericProfile(c, "linkedin", "https://www.linkedin.com/in/{u}",
                       negative=["page not found"]),
        GenericProfile(c, "xing", "https://www.xing.com/profile/{u}",
                       negative=["not found"]),
        GenericProfile(c, "angel", "https://angel.co/u/{u}",
                       negative=["not found"]),
        GenericProfile(c, "crunchbase", "https://www.crunchbase.com/person/{u}",
                       negative=["not found"]),
        GenericProfile(c, "wellfound", "https://wellfound.com/u/{u}",
                       negative=["not found"]),
        GenericProfile(c, "stackshare", "https://stackshare.io/{u}",
                       negative=["not found"]),
        GenericProfile(c, "f6s", "https://www.f6s.com/{u}",
                       negative=["not found"]),
    ]


class CommentCrawler:
    SELECTORS = ["div[itemprop='comment']", "div.comment-body", "div.comment-content",
                 "li.comment", "article.comment", "div.comment", ".comment-text",
                 ".comment__content", "[class*='CommentBody']", "[class*='comment']",
                 "div#disqus_thread", "ol.comment-list"]

    def __init__(self, c, max_depth=2, max_pages=30):
        self.c = c
        self.max_depth = max_depth
        self.max_pages = max_pages

    async def _wp(self, base):
        r = await self.c.fetch(f"{base.rstrip('/')}/wp-json/wp/v2/comments",
                               params={"per_page": 100}, as_text=True)
        if r.get("status") != 200:
            return []
        try:
            d = json.loads(r["text"])
            if not isinstance(d, list):
                return []
            out = []
            for c in d:
                txt = BeautifulSoup(c.get("content", {}).get("rendered", ""),
                                    "lxml").get_text(" ", strip=True)
                if _is_boilerplate(txt):
                    continue
                out.append({"comment_id": str(c.get("id")),
                            "author": c.get("author_name"),
                            "text": txt,
                            "published_at": c.get("date"),
                            "platform": "wordpress"})
            return out
        except Exception:
            return []

    async def _rss(self, base):
        out = []
        for p in ("/feed", "/rss", "/atom.xml", "/feed.xml", "/rss.xml", "/feeds/posts/default"):
            r = await self.c.fetch(f"{base.rstrip('/')}{p}", as_text=True)
            if r.get("status") != 200:
                continue
            low = r.get("text", "").lower()[:500]
            if "<rss" not in low and "<feed" not in low:
                continue
            try:
                soup = BeautifulSoup(r["text"], "xml")
                for it in soup.find_all(["item", "entry"]):
                    t = (it.find("title").get_text(strip=True) if it.find("title") else "")
                    d = it.find(["description", "content", "summary"])
                    desc = BeautifulSoup(d.get_text(), "lxml").get_text(" ", strip=True) if d else ""
                    lnk = (it.find("link").get_text(strip=True) if it.find("link") else "")
                    pub = (it.find(["pubDate", "updated"]).get_text(strip=True)
                           if it.find(["pubDate", "updated"]) else "")
                    txt = f"{t} — {desc}" if t else desc
                    if _is_boilerplate(txt):
                        continue
                    out.append({"comment_id": hashlib.md5(txt.encode()).hexdigest()[:12],
                                "author": None, "text": txt,
                                "published_at": pub, "url": lnk, "platform": "rss"})
            except Exception:
                pass
            break
        return out

    def _html_comments(self, html_text, page_url):
        soup = BeautifulSoup(html_text, "lxml")
        found, seen = [], set()
        for s in soup.find_all("script", type="application/ld+json"):
            try:
                j = json.loads(s.string or "{}")
                items = j if isinstance(j, list) else [j]
                for it in items:
                    if isinstance(it, dict) and it.get("@type") == "Comment":
                        txt = it.get("text", "")
                        if _is_boilerplate(txt):
                            continue
                        found.append({"comment_id": hashlib.md5(txt.encode()).hexdigest()[:12],
                                      "author": (it.get("author") or {}).get("name")
                                                if isinstance(it.get("author"), dict) else None,
                                      "text": txt,
                                      "published_at": it.get("dateCreated"),
                                      "url": page_url, "platform": "jsonld"})
            except Exception:
                continue
        for sel in self.SELECTORS:
            try:
                for el in soup.select(sel):
                    txt = el.get_text(" ", strip=True)[:3000]
                    if _is_boilerplate(txt):
                        continue
                    key = hashlib.md5(txt.encode()).hexdigest()[:10]
                    if key in seen:
                        continue
                    seen.add(key)
                    a = el.find(["a", "span"], class_=re.compile(r"author|user|name", re.I))
                    found.append({"comment_id": key,
                                  "author": a.get_text(strip=True)[:60] if a else None,
                                  "text": txt, "published_at": None,
                                  "url": page_url, "platform": "web"})
            except Exception:
                continue
        return found

    async def scrape(self, seed, mp=10, mc=500):
        if not (seed.startswith("http") or "." in seed):
            return {"platform": "web", "available": False,
                    "reason": "not_a_domain", "comments": []}
        base = seed if seed.startswith("http") else f"https://{seed}"
        out = []
        for c in await self._wp(base):
            out.append(c)
        for c in await self._rss(base):
            out.append(c)
        frontier = [(base, 0)]
        visited, pages = set(), 0
        while frontier and pages < self.max_pages and len(out) < mc:
            url, depth = frontier.pop(0)
            if url in visited:
                continue
            visited.add(url)
            pages += 1
            r = await self.c.fetch(url)
            if r.get("status") != 200:
                continue
            for c in self._html_comments(r["text"], url):
                out.append(c)
                if len(out) >= mc:
                    break
            if depth < self.max_depth:
                soup = BeautifulSoup(r["text"], "lxml")
                host = urllib.parse.urlparse(base).netloc
                for a in soup.find_all("a", href=True):
                    nxt = urllib.parse.urljoin(url, a["href"])
                    if urllib.parse.urlparse(nxt).netloc == host and nxt not in visited:
                        if re.search(r"comment|post|thread|discuss|reply", nxt, re.I):
                            frontier.insert(0, (nxt, depth + 1))
                        else:
                            frontier.append((nxt, depth + 1))
        return {"platform": "web", "available": bool(out),
                "seed": seed, "pages_crawled": pages, "comments": out}


_DORK_TEMPLATES = [
    '"{u}" inurl:comment', '"{u}" inurl:comments', '"{u}" inurl:reply', '"{u}" inurl:thread',
    '"{u}" "posted by"', '"{u}" "said:"', '"{u}" "commented"',
    'site:reddit.com "{u}"', 'site:news.ycombinator.com "{u}"', 'site:stackoverflow.com "{u}"',
    'site:quora.com "{u}"', 'site:medium.com "{u}"', 'site:dev.to "{u}"', 'site:producthunt.com "{u}"',
    'site:disqus.com "{u}"', 'site:blogspot.com "{u}"', 'site:wordpress.com "{u}"',
    'site:github.com "{u}" inurl:issues', 'site:github.com "{u}" inurl:pull',
    'site:news.ycombinator.com/user?id={u}', 'site:lemmy.world "{u}"', 'site:gab.com "{u}"',
    'site:rumble.com "{u}"', 'site:odysee.com "{u}"', 'site:stackexchange.com "{u}"',
    'site:twitter.com "{u}"', 'site:x.com "{u}"', 'site:mastodon.social "{u}"',
    'site:bsky.app "{u}"', 'site:tumblr.com "{u}"', 'site:quora.com "{u}" comments',
    'site:steamcommunity.com "{u}"', 'site:imgur.com "{u}"', 'site:9gag.com "{u}"',
    'site:vimeo.com "{u}"', 'site:dailymotion.com "{u}"', 'site:soundcloud.com "{u}"',
    'site:bandcamp.com "{u}"', 'site:substack.com "{u}"', 'site:hashnode.com "{u}"',
    'site:gitlab.com "{u}"', 'site:codeberg.org "{u}"', 'site:discourse.org "{u}"',
]


class GoogleDorker:
    def __init__(self, c, keys):
        self.c = c
        self.keys = keys
        self.gkey = keys.get("GOOGLE_API_KEY")
        self.gcx = keys.get("GOOGLE_CX")
        self.bkey = keys.get("BING_API_KEY")
        self.brkey = keys.get("BRAVE_API_KEY")

    async def _gapi(self, q, n=10):
        if not (self.gkey and self.gcx):
            return None
        r = await self.c.fetch("https://www.googleapis.com/customsearch/v1",
                               params={"key": self.gkey, "cx": self.gcx, "q": q, "num": min(n, 10)},
                               as_text=True)
        try:
            items = json.loads(r["text"]).get("items", [])
            return [{"engine": "google", "url": it.get("link"),
                     "title": it.get("title"), "snippet": it.get("snippet")} for it in items]
        except Exception:
            return None

    async def _ddg(self, q):
        r = await self.c.fetch("https://html.duckduckgo.com/html/", method="POST",
                               data={"q": q},
                               headers={"Content-Type": "application/x-www-form-urlencoded"})
        if r.get("status") != 200:
            return []
        out = []
        for m in re.finditer(
            r'<a[^>]+class="result__a"[^>]+href="([^"]+)"[^>]*>(.*?)</a>.*?'
            r'<a[^>]+class="result__snippet"[^>]*>(.*?)</a>',
            r["text"], re.S):
            url, title, snip = m.group(1), m.group(2), m.group(3)
            if "uddg=" in url:
                try:
                    url = urllib.parse.unquote(
                        urllib.parse.parse_qs(urllib.parse.urlparse(url).query).get("uddg", [url])[0])
                except Exception:
                    pass
            out.append({"engine": "duckduckgo", "url": html.unescape(url),
                        "title": re.sub(r"<[^>]+>", "", html.unescape(title)),
                        "snippet": re.sub(r"<[^>]+>", "", html.unescape(snip))})
        return out

    async def _bing(self, q):
        r = await self.c.fetch("https://www.bing.com/search",
                               params={"q": q, "count": 20})
        if r.get("status") != 200:
            return []
        out = []
        for m in re.finditer(
            r'<li class="b_algo".*?<h2><a[^>]+href="([^"]+)"[^>]*>(.*?)</a></h2>'
            r'.*?<p[^>]*>(.*?)</p>',
            r["text"], re.S):
            out.append({"engine": "bing", "url": html.unescape(m.group(1)),
                        "title": re.sub(r"<[^>]+>", "", html.unescape(m.group(2))),
                        "snippet": re.sub(r"<[^>]+>", "", html.unescape(m.group(3)))})
        return out

    async def _brave(self, q):
        if self.brkey:
            r = await self.c.fetch("https://api.search.brave.com/res/v1/web/search",
                                   params={"q": q, "count": 10},
                                   headers={"X-Subscription-Token": self.brkey,
                                            "Accept": "application/json"}, as_text=True)
            try:
                j = json.loads(r["text"])
                return [{"engine": "brave_api", "url": it.get("url"),
                         "title": it.get("title"), "snippet": it.get("description")}
                        for it in j.get("web", {}).get("results", [])]
            except Exception:
                pass
        r = await self.c.fetch("https://search.brave.com/search",
                               params={"q": q, "source": "web"})
        if r.get("status") != 200:
            return []
        out = []
        for m in re.finditer(
            r'<a[^>]+href="(https?://[^"]+)"[^>]*class="[^"]*heading-serpresult[^"]*"[^>]*>(.*?)</a>'
            r'.*?<p[^>]*>(.*?)</p>',
            r["text"], re.S):
            out.append({"engine": "brave", "url": html.unescape(m.group(1)),
                        "title": re.sub(r"<[^>]+>", "", html.unescape(m.group(2))),
                        "snippet": re.sub(r"<[^>]+>", "", html.unescape(m.group(3)))})
        return out

    async def _mojeek(self, q):
        r = await self.c.fetch("https://www.mojeek.com/search", params={"q": q})
        if r.get("status") != 200:
            return []
        soup = BeautifulSoup(r["text"], "lxml")
        out = []
        for a in soup.select("a.title"):
            href = a.get("href", "")
            if href.startswith("http"):
                out.append({"engine": "mojeek", "url": href,
                            "title": a.get_text(strip=True), "snippet": ""})
        return out[:10]

    async def _startpage(self, q):
        r = await self.c.fetch("https://www.startpage.com/sp/search",
                               params={"query": q})
        if r.get("status") != 200:
            return []
        soup = BeautifulSoup(r["text"], "lxml")
        out = []
        for a in soup.select("a.result-link,.w-gl__result-title"):
            href = a.get("href", "")
            if href.startswith("http"):
                out.append({"engine": "startpage", "url": href,
                            "title": a.get_text(strip=True), "snippet": ""})
        return out[:10]

    async def run(self, u, mx=40, max_per=10):
        u = u.lstrip("@")
        templates = _DORK_TEMPLATES[:mx]
        all_r, seen = [], set()
        console.print(f"[cyan]Dorking '{u}' across {len(templates)} templates...[/]")
        for i, t in enumerate(templates, 1):
            q = t.replace("{u}", u)
            results = await self._gapi(q, max_per) if self.gkey and self.gcx else None
            if not results:
                results = await self._ddg(q)
            if not results:
                results = await self._bing(q)
            if not results:
                results = await self._brave(q)
            if not results:
                results = await self._mojeek(q)
            if not results:
                results = await self._startpage(q)
            n_new = 0
            for r in (results or [])[:max_per]:
                if r["url"] not in seen:
                    seen.add(r["url"])
                    r["query"] = q
                    all_r.append(r)
                    n_new += 1
            if n_new:
                console.print(f"  [dim][{i}/{len(templates)}] {q} → +{n_new}[/]")
            await asyncio.sleep(random.uniform(0.8, 1.8))
        console.print(f"[green]✓ Dorking: {len(all_r)} unique results[/]")
        return {"platform": "dorking", "available": True, "username": u,
                "queries_run": len(templates), "comments": [], "results": all_r}


async def _run_one(name, coro_fn, *a, **kw):
    try:
        r = await coro_fn(*a, **kw)
        avail = r.get("available", True)
        n = len(r.get("comments", []))
        if not avail:
            console.print(f"[yellow]○ {name}: not available ({r.get('reason', '')})[/]")
        else:
            color = "green" if n > 0 else "dim"
            console.print(f"[{color}]✓ {name}: {n} comments[/]")
        return r
    except Exception as e:
        console.print(f"[red]✗ {name}: {e}[/]")
        return {"platform": name.lower(), "available": False,
                "comments": [], "error": str(e)}


async def _run_all(target, opts):
    keys = APIKeyStore()
    use_api = opts.get("use_api", True)
    api = APIInterrogator(None, keys)
    tor = TorManager()
    tor_ok = tor.start()
    if tor_ok:
        console.print("[dim]Tor: available (fallback only)[/]")
    else:
        console.print("[dim]Tor: unavailable (direct)[/]")
    if use_api:
        enabled = [k for k, v in api.adapters.items() if any(
            keys.has(x) for x in ("GOOGLE_API_KEY", "REDDIT_CLIENT_ID", "GITHUB_TOKEN",
                                   "STACKEXCHANGE_KEY", "YOUTUBE_API_KEY", "MASTODON_TOKEN",
                                   "BLUESKY_TOKEN", "HACKERNEWS_KEY", "DEVTO_API_KEY",
                                   "SUBSTACK_TOKEN", "STEAM_API_KEY", "VIMEO_TOKEN",
                                   "DAILYMOTION_KEY"))]
        if enabled:
            console.print(f"[dim]API adapters active: {', '.join(enabled)}[/]")
        else:
            console.print("[dim]API adapters: no keys configured (native only)[/]")
    results = []
    async with HardClient(tor=tor, rate=3.0, rotate_every=30,
                          use_tor_by_default=False) as hc:
        api.c = hc
        for a in api.adapters.values():
            a.c = hc

        async def try_api(platform, user, **kw):
            if not use_api:
                return None
            r = await api.query(platform, user, **kw)
            if r.get("available") and r.get("comments"):
                return r
            return None

        tasks = []
        async def wrap_native(name, coro_fn, platform_key, *a, **kw):
            api_r = await try_api(platform_key, target, mp=opts.get("max_posts", 10),
                                  mc=opts.get("max_comments", 200))
            if api_r:
                console.print(f"[cyan]◆ {name} [API]: {len(api_r.get('comments', []))} comments[/]")
                return api_r
            return await _run_one(name, coro_fn, *a, **kw)

        tasks.append(wrap_native("YouTube", YouTubeNative(hc).scrape, "youtube",
                                 target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(wrap_native("Reddit", RedditNative(hc).scrape, "reddit",
                                 target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(wrap_native("GitHub", GitHubNative(hc).scrape, "github",
                                 target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(wrap_native("StackOverflow", StackOverflowNative(hc).scrape, "stackoverflow",
                                 target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(wrap_native("Mastodon", MastodonNative(hc, opts.get("mastodon_inst", "mastodon.social")).scrape,
                                 "mastodon", target, mp=opts.get("max_posts", 10),
                                 mc=opts.get("max_comments", 200),
                                 inst=opts.get("mastodon_inst", "mastodon.social")))
        tasks.append(wrap_native("Bluesky", BlueskyNative(hc).scrape, "bluesky",
                                 target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(wrap_native("HackerNews", HackerNewsNative(hc).scrape, "hackernews",
                                 target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(wrap_native("Lemmy", LemmyNative(hc).scrape, "lemmy",
                                 target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(wrap_native("DevTo", DevToNative(hc).scrape, "devto",
                                 target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(wrap_native("Substack", SubstackNative(hc).scrape, "substack",
                                 target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(wrap_native("Dailymotion", DailymotionNative(hc).scrape, "dailymotion",
                                 target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(wrap_native("Vimeo", VimeoNative(hc).scrape, "vimeo",
                                 target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(wrap_native("Steam", SteamNative(hc).scrape, "steam",
                                 target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(_run_one("Instagram", InstagramNative(hc).scrape,
                              target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(_run_one("TikTok", TikTokNative(hc).scrape,
                              target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(_run_one("X/Twitter", XNative(hc).scrape,
                              target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(_run_one("Facebook", FacebookNative(hc).scrape,
                              target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(_run_one("Kbin", KbinNative(hc).scrape,
                              target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(_run_one("Gab", GabNative(hc).scrape,
                              target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(_run_one("Truth Social", TruthSocialNative(hc).scrape,
                              target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(_run_one("Rumble", RumbleNative(hc).scrape,
                              target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(_run_one("BitChute", BitchuteNative(hc).scrape,
                              target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(_run_one("GitLab", GitLabNative(hc).scrape,
                              target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(_run_one("Quora", QuoraNative(hc).scrape,
                              target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(_run_one("Medium", MediumNative(hc).scrape,
                              target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(_run_one("Hashnode", HashnodeNative(hc).scrape,
                              target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(_run_one("WordPress", WordPressNative(hc).scrape,
                              target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(_run_one("Blogger", BloggerNative(hc).scrape,
                              target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(_run_one("Tumblr", TumblrNative(hc).scrape,
                              target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(_run_one("Flickr", FlickrNative(hc).scrape,
                              target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(_run_one("SoundCloud", SoundCloudNative(hc).scrape,
                              target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(_run_one("Bandcamp", BandcampNative(hc).scrape,
                              target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(_run_one("Mixcloud", MixcloudNative(hc).scrape,
                              target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(_run_one("9GAG", NineGagNative(hc).scrape,
                              target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(_run_one("Imgur", ImgurNative(hc).scrape,
                              target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(_run_one("Newgrounds", NewgroundsNative(hc).scrape,
                              target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(_run_one("Rentry", RentryNative(hc).scrape,
                              target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(_run_one("Archive", ArchiveNative(hc).scrape,
                              target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        tasks.append(_run_one("Odysee", OdyseeNative(hc).scrape,
                              target, mp=opts.get("max_posts", 10), mc=opts.get("max_comments", 200)))
        for gp in _build_extra_platforms(hc, opts):
            tasks.append(_run_one(gp.name, gp.scrape, target,
                                  mp=opts.get("max_posts", 10),
                                  mc=opts.get("max_comments", 200)))
        tasks.append(_run_one("CommentCrawler", CommentCrawler(hc).scrape, target,
                              mp=opts.get("max_posts", 10),
                              mc=opts.get("max_comments", 200)))
        d = GoogleDorker(hc, keys)
        tasks.append(_run_one("Dorking", d.run, target,
                              mx=opts.get("max_dorks", 40), max_per=10))
        results = await asyncio.gather(*tasks, return_exceptions=False)
    return results


def _print_banner():
    console.print(f"[bold cyan]{BANNER}[/]")
    console.print(Panel.fit(
        f"[bold]COMHUNT[/] — comment harvesting and threat intelligence platform\n"
        f"[dim]Author: {AUTHOR}[/]",
        border_style="cyan"))


def _parse_args(argv):
    opts = {"max_posts": 10, "max_comments": 200, "max_dorks": 40,
            "use_api": True, "mastodon_inst": "mastodon.social"}
    target = None
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"):
            print("Usage: 5.py <target> [--max-posts N] [--max-comments N] [--no-api]")
            print("Env or ~/.comhunt_keys.json: GOOGLE_API_KEY GOOGLE_CX BING_API_KEY")
            print("BRAVE_API_KEY GITHUB_TOKEN REDDIT_CLIENT_ID REDDIT_CLIENT_SECRET")
            print("STACKEXCHANGE_KEY YOUTUBE_API_KEY MASTODON_TOKEN BLUESKY_TOKEN")
            print("DEVTO_API_KEY SUBSTACK_TOKEN STEAM_API_KEY VIMEO_TOKEN DAILYMOTION_KEY")
            sys.exit(0)
        elif a == "--max-posts":
            opts["max_posts"] = int(argv[i + 1]); i += 1
        elif a == "--max-comments":
            opts["max_comments"] = int(argv[i + 1]); i += 1
        elif a == "--max-dorks":
            opts["max_dorks"] = int(argv[i + 1]); i += 1
        elif a == "--no-api":
            opts["use_api"] = False
        elif a.startswith("--"):
            print(f"[!] unknown option: {a}")
        else:
            target = a
        i += 1
    return target, opts


def _write_outputs(results, out_dir="comhunt_out"):
    os.makedirs(out_dir, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    base = os.path.join(out_dir, f"comhunt_{ts}")
    json.dump(results, open(base + ".json", "w"), ensure_ascii=False, indent=2, default=str)
    all_comments = []
    for r in results:
        for c in r.get("comments", []):
            c = dict(c)
            c["platform"] = r.get("platform", "?")
            all_comments.append(c)
    all_comments = _enrich(all_comments)
    with open(base + ".csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["platform", "comment_id", "author", "text", "published_at",
                    "likes", "threat_score", "threat_level", "sentiment", "iocs"])
        for c in all_comments:
            w.writerow([c.get("platform"), c.get("comment_id"), c.get("author"),
                        (c.get("text") or "")[:500], c.get("published_at"),
                        c.get("likes"), c.get("threat", {}).get("score"),
                        c.get("threat", {}).get("level"),
                        c.get("sentiment", {}).get("label"),
                        json.dumps(c.get("iocs", {}), ensure_ascii=False)])
    console.print(f"[green]✓ Wrote {base}.json and {base}.csv ({len(all_comments)} comments)[/]")
    return base


def main():
    _print_banner()
    target, opts = _parse_args(sys.argv[1:])
    if not target:
        console.print("[yellow]Usage: 5.py <target> [--max-posts N] [--max-comments N] [--no-api][/]")
        sys.exit(1)
    console.print(f"[bold]Target:[/] {target}")
    results = asyncio.run(_run_all(target, opts))
    _write_outputs(results)


if __name__ == "__main__":
    main()
