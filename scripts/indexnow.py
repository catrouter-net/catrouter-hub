#!/usr/bin/env python3
"""向 IndexNow（api.indexnow.org / Bing）提交 CatRouter 模型索引的 URL。

IndexNow 密钥文件放在站点根目录（<key>.txt），由本脚本自动识别。

用法：
    python3 scripts/indexnow.py                # 提交 sitemap.xml 里的全部 URL
    python3 scripts/indexnow.py --only-changed # 只提交最近一次提交里变更过的页面（CI 用）
    python3 scripts/indexnow.py --dry-run      # 只打印，不发送
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOST = "catrouter-net.github.io"
SITE_PREFIX = "/catrouter-hub/"
ENDPOINTS = [
    "https://api.indexnow.org/indexnow",
    "https://www.bing.com/indexnow",
]


def find_key():
    for p in glob.glob(os.path.join(ROOT, "*.txt")):
        name = os.path.splitext(os.path.basename(p))[0]
        if re.fullmatch(r"[0-9a-f]{32}", name):
            content = open(p, encoding="utf-8").read().strip()
            if content == name:
                return name
    raise SystemExit("未找到 IndexNow 密钥文件（32 位十六进制 <key>.txt）")


def sitemap_urls():
    s = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
    return re.findall(r"<loc>([^<]+)</loc>", s)


def changed_urls():
    try:
        out = subprocess.check_output(
            ["git", "-C", ROOT, "diff", "--name-only", "HEAD~1", "HEAD"], text=True
        ).splitlines()
    except Exception:
        return None
    urls = []
    for f in out:
        if f.endswith("index.html"):
            d = os.path.dirname(f)
            u = f"https://{HOST}{SITE_PREFIX}" + (d + "/" if d else "")
            urls.append(u)
        elif f in ("sitemap.xml", "llms.txt", "llms-full.txt"):
            urls.append(f"https://{HOST}{SITE_PREFIX}")
    return sorted(set(urls))


def submit(endpoint, payload):
    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": "CatRouter-IndexNow/1.0"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception as e:  # noqa: BLE001
        return f"ERR {e}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only-changed", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    key = find_key()
    urls = sitemap_urls()
    if args.only_changed:
        ch = changed_urls()
        urls = [u for u in urls if u in set(ch or [])] or (ch or [])
    if not urls:
        print("没有需要提交的 URL")
        return
    # IndexNow 要求密钥文件位于 host 根目录（由 catrouter-net.github.io 仓库托管）
    key_location = f"https://{HOST}/{key}.txt"
    payload = {"host": HOST, "key": key, "keyLocation": key_location, "urlList": urls}
    print(f"IndexNow: {len(urls)} URLs -> {', '.join(ENDPOINTS)}")
    print(f"keyLocation: {key_location}")
    if args.dry_run:
        print("\n".join(urls[:10]) + ("\n..." if len(urls) > 10 else ""))
        return
    for ep in ENDPOINTS:
        status = submit(ep, payload)
        print(f"  {ep} -> {status}")
        time.sleep(1)


if __name__ == "__main__":
    main()
