#!/usr/bin/env python3
"""网易云音乐每日自动签到（零依赖，仅标准库）。

用法：
    NETEASE_COOKIE='MUSIC_U=xxxx; __csrf=yyyy' python3 main.py

NETEASE_COOKIE 可以是完整的 Cookie 字符串，也可以只填 MUSIC_U 的值。
Cookie 只从环境变量读取，绝不要写进代码或提交到仓库。
在 GitHub Actions 中通过仓库 Secret `NETEASE_COOKIE` 注入。
"""

import json
import os
import sys
import time
import urllib.error
import urllib.request

API = "https://music.163.com/api/point/dailyTask?type={type}"
# type=0 移动端签到，type=1 网页/PC 端签到，两种经验可分别领取
SIGN_TYPES = [(0, "移动端"), (1, "网页端")]


def build_cookie(raw: str) -> str:
    raw = raw.strip()
    if "=" not in raw:  # 只填了 MUSIC_U 的值
        return f"MUSIC_U={raw}"
    return raw


def sign_once(cookie: str, sign_type: int) -> dict:
    req = urllib.request.Request(
        API.format(type=sign_type),
        headers={
            "Cookie": cookie,
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            ),
            "Referer": "https://music.163.com/",
        },
    )
    last_err = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                return json.loads(resp.read().decode("utf-8", "replace"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            last_err = e
            if attempt < 2:
                time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"请求失败: {last_err}")


def main() -> int:
    raw = os.environ.get("NETEASE_COOKIE", "").strip()
    if not raw:
        print("未设置环境变量 NETEASE_COOKIE，无法签到。", file=sys.stderr)
        print("本地运行示例: NETEASE_COOKIE='MUSIC_U=xxxx' python3 main.py", file=sys.stderr)
        return 2

    cookie = build_cookie(raw)
    if "MUSIC_U=" not in cookie:
        print("NETEASE_COOKIE 中缺少 MUSIC_U，请检查 Cookie 是否完整。", file=sys.stderr)
        return 2

    ok = 0
    for sign_type, label in SIGN_TYPES:
        try:
            result = sign_once(cookie, sign_type)
        except RuntimeError as e:
            print(f"[{label}] {e}")
            continue

        code = result.get("code")
        if code == 200:
            point = result.get("point", "?")
            print(f"[{label}] 签到成功，获得 {point} 点经验/积分。")
            ok += 1
        elif code == -2:
            print(f"[{label}] 今天已经签到过了。")
            ok += 1
        elif code == 301:
            print(f"[{label}] 未登录或 Cookie 已失效（code=301），请更新 NETEASE_COOKIE。")
        else:
            msg = result.get("msg") or result.get("message") or ""
            print(f"[{label}] 签到未成功，code={code} {msg}".rstrip())

    if ok:
        print(f"完成：{ok}/{len(SIGN_TYPES)} 种签到已处理。")
        return 0
    print("全部签到均未成功，请检查 Cookie 是否有效。", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
