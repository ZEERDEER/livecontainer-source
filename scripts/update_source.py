#!/usr/bin/env python3
"""Regenerate apps.json for the LiveContainer source.

Sources:
- GestaltX: huami1314/GestaltX GitHub releases
- Roam Control: seanhowarthdev/Roam-Control GitHub releases
- twoyi: scrape https://twoyi.app/ios/ for the current IPA link
- iPadn: mengangs/ipadn GitHub releases (standard build)
- Facet: huami1314/Facet GitHub releases
- S2Arm: jhaizhou-ops/S2Arm GitHub releases (iOS IPA)
- LiquidGlassHelper: zhosix/LiquidGlassHelper GitHub releases (iOS IPA)
- iLoader X: iamgasgass/iLoaderX GitHub releases (iOS IPA)
- iReloc: copymuse/iReloc GitHub releases (iOS IPA)
- 3uFPSync-iOS: soci-art/3uFPSync-iOS GitHub releases (iOS IPA)
- SideKite: zhosix/sidekite GitHub releases (iOS IPA)
- LiveContainer+SideStore: LiveContainer/LiveContainer nightly release
  (rolling tag, combined LiveContainer+SideStore IPA)

If a fetch fails, the previous entry is kept so a transient error
never wipes an app from the source.
"""

import json
import os
import re
import urllib.request
from datetime import date

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "apps.json")

APPS = [
    {
        "name": "GestaltX",
        "bundleIdentifier": "com.huami.gestultx",
        "developerName": "huami1314",
        "subtitle": "MobileGestalt editor",
        "localizedDescription": "MobileGestalt editor for iOS.",
        "kind": "github",
        "repo": "huami1314/GestaltX",
        "iconURL": "https://raw.githubusercontent.com/huami1314/GestaltX/main/GestaltX/Assets.xcassets/AppIcon.appiconset/AppIcon.png",
    },
    {
        "name": "Roam Control",
        "bundleIdentifier": "com.roamcontrol",
        "developerName": "seanhowarthdev",
        "subtitle": "Choose, test and move an iPhone's reported location",
        "localizedDescription": "Choose, test and move an iPhone's reported location.",
        "kind": "github",
        "repo": "seanhowarthdev/Roam-Control",
        "iconURL": "https://raw.githubusercontent.com/seanhowarthdev/Roam-Control/main/Documentation/Images/RoamControl-AppIcon-v2-source.png",
    },
    {
        "name": "twoyi",
        "bundleIdentifier": "app.twoyi",
        "developerName": "weishu",
        "subtitle": "A full Android, inside one app",
        "localizedDescription": "A full Android system inside one app. No jailbreak, no JIT.",
        "kind": "twoyi",
        "iconURL": "https://twoyi.app/assets/app-icon.png",
    },
    {
        "name": "Tamio",
        "bundleIdentifier": "sb.moe.tamio",
        "developerName": "zxfccmm4",
        "subtitle": "Native iOS SSH client with Ghostty terminal",
        "localizedDescription": "Native iOS/iPadOS & macOS SSH client with Ghostty terminal, live telemetry charts, SFTP and iCloud sync.",
        "kind": "github",
        "repo": "zxfccmm4/tamio",
        "iconURL": "https://raw.githubusercontent.com/zxfccmm4/tamio/main/Application/TamioMobile/TamioMobile/Application/Assets.xcassets/TamioLogo.imageset/TamioLogo.png",
        # tag looks like v0.2.21-ios.8 -> version 0.2.21, build 8
        "tag_regex": r"v?([\d.]+)-ios\.(\d+)",
    },
    {
        "name": "WrapPin",
        "bundleIdentifier": "com.suversal.wrappin",
        "developerName": "suversal",
        "subtitle": "iOS 27+ 本机虚拟定位与步行路线测试工具",
        "localizedDescription": "iOS 27+ 本机虚拟定位与步行路线测试工具。",
        "kind": "github",
        "repo": "suversal/WrapPin",
        "iconURL": "https://raw.githubusercontent.com/suversal/WrapPin/main/WrapPin/Resources/Assets.xcassets/AppIcon.appiconset/WrapPin-AppIcon-Light.png",
        # two variants are published; Standard is the one signable with a free Apple ID
        "asset_match": "Standard",
    },
    {
        "name": "Nestvane",
        "bundleIdentifier": "com.atomsprout.nestvane",
        "developerName": "atomsprout",
        "subtitle": "Android 17 running inside an iOS app, without JIT",
        "localizedDescription": "Android 17 running inside an iOS app, without JIT.",
        "kind": "github",
        "repo": "atomsprout/nestvane",
        "iconURL": "https://raw.githubusercontent.com/atomsprout/nestvane/main/ios/Assets.xcassets/AppIcon.appiconset/AppIcon.png",
    },
    {
        "name": "Reloc",
        "bundleIdentifier": "dev.reloc.ios",
        "developerName": "Reukix",
        "subtitle": "虚拟定位与轨迹模拟",
        "localizedDescription": "基于本地回环的 iOS 虚拟定位与轨迹模拟：地图选点、沿真实道路规划轨迹、Apple 快捷指令支持。",
        "kind": "github",
        "repo": "Reukix/Reloc",
        "iconURL": "https://raw.githubusercontent.com/Reukix/Reloc/main/Reloc/Resources/Assets.xcassets/AppIcon.appiconset/AppIcon.png",
    },
    {
        "name": "WQManager",
        "bundleIdentifier": "mumu.pduola.WQManager",
        "developerName": "hseons",
        "subtitle": "iOS 26+ 应用数据备份与缓存清理",
        "localizedDescription": "iOS 26+ 应用数据管理：备份应用数据容器为可校验的 .wqbackup 包、安全还原、按应用清理缓存与临时文件，全程本地，无账号无云端。",
        "kind": "github",
        "repo": "hseons/WQManager",
        "iconURL": "https://raw.githubusercontent.com/hseons/WQManager/main/WQManager/WQManager/Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png",
    },
    {
        "name": "iPadn",
        "bundleIdentifier": "app.local.iPadn",
        "developerName": "mengangs",
        "subtitle": "App Store IPA 下载与历史版本安装工具",
        "localizedDescription": "在 iPhone 和 iPad 上搜索、下载、安装你拥有的 App：历史版本、已下架应用、多地区比价、TestFlight 下载与原生安装。",
        "kind": "github",
        "repo": "mengangs/ipadn",
        "iconURL": "https://raw.githubusercontent.com/mengangs/ipadn/main/docs/images/icon.png",
        # 标准版文件名写死：公开仓库已归档停在 v2.3.5，API 返回的 .ipa 顺序是精简版在前，不加筛选会错拿 lite 版
        "asset_match": "iPadn-2.3.5-unsigned.ipa",
    },
    {
        "name": "Facet",
        "bundleIdentifier": "com.huami.facet",
        "developerName": "huami1314",
        "subtitle": "iOS Wallet 卡面、状态栏与系统自定义工具",
        "localizedDescription": "iOS Wallet card face, status bar & system customization utility (iOS 16.0–27.3 RC)。",
        "kind": "github",
        "repo": "huami1314/Facet",
        "iconURL": "https://raw.githubusercontent.com/huami1314/Facet/main/Sources/Assets.xcassets/AppIcon.appiconset/AppIcon.png",
        # 资产名形如 Facet_<版本>.ipa，每版只有一个 IPA，同 release 另有 CHANGELOG 文件
        "asset_match": "Facet_",
    },
    {
        "name": "S2Arm",
        "bundleIdentifier": "io.s2arm.games",
        "developerName": "jhaizhou-ops",
        "subtitle": "在 iPhone / iPad 上原生运行自备的 Switch 游戏（Beta，iOS 18+）",
        "localizedDescription": "把自备的 Switch 游戏原生带到 iPhone / iPad：游戏代码重写为 ARM64，图形直通 Metal（Beta，需自备游戏与密钥，iOS 18+）。",
        "kind": "github",
        "repo": "jhaizhou-ops/S2Arm",
        "iconURL": "https://raw.githubusercontent.com/jhaizhou-ops/S2Arm/main/launchers/macos/Branding/AppIcon-iOS.png",
        # 资产名固定为 S2Arm.ipa，每版只有一个 IPA，同 release 另有 Android/macOS/Windows 包
        "asset_match": "S2Arm.ipa",
    },
    {
        "name": "液态玻璃助手",
        "bundleIdentifier": "com.zhosix.glass",
        "developerName": "zhosix",
        "subtitle": "数据层开启微信 / QQ / X / 微博 / 淘宝 / 小红书的 iOS 26+ 液态玻璃界面",
        "localizedDescription": "液态玻璃助手：数据层开启微信 / QQ / X / 微博 / 淘宝 / 小红书的 iOS 26+ 液态玻璃界面（不注入、不重签、不越狱）。",
        "kind": "github",
        "repo": "zhosix/LiquidGlassHelper",
        # 图标用仓库内 AppIcon 原图，不用作者头像
        "iconURL": "https://raw.githubusercontent.com/zhosix/LiquidGlassHelper/main/Resources/Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png",
        # 资产名形如 LiquidGlassHelper-<版本>.ipa，每版只有一个 IPA
        "asset_match": "LiquidGlassHelper-",
    },
    {
        "name": "iLoader X",
        "bundleIdentifier": "com.iamgasgass.iloaderx",
        "developerName": "iamgasgass",
        "subtitle": "在 iPhone 上直接安装 SideStore 与 LiveContainer，无需电脑（iOS 17.4+）",
        "localizedDescription": "iLoader X：在 iPhone 本机安装 SideStore 与 LiveContainer，无需电脑（iOS 17.4+，iOS 27 可自配对）。SideInstaller 的 fork。",
        "kind": "github",
        "repo": "iamgasgass/iLoaderX",
        # 图标用 README 头图 docs/icon.png，不用作者头像
        "iconURL": "https://raw.githubusercontent.com/iamgasgass/iLoaderX/main/docs/icon.png",
        # 资产名固定为 iLoaderX.ipa，同 release 另有 iLoaderX.tipa（TrollStore 版）
        "asset_match": "iLoaderX.ipa",
    },
    {
        "name": "iReloc",
        "bundleIdentifier": "dev.ireloc.ios",
        "developerName": "copymuse",
        "subtitle": "本机虚拟外设定位模拟（iOS 16+，无需电脑与配对文件）",
        "localizedDescription": "iReloc：面向 iPhone 与 iPad 的本机虚拟外设定位模拟工具，地图选点、轨迹模拟、虚拟摇杆与快捷指令（iOS 16+）。原 Reloc 停更后的二次修改版。",
        "kind": "github",
        "repo": "copymuse/iReloc",
        # 图标用 README 头图 docs/icon.png，不用作者头像
        "iconURL": "https://raw.githubusercontent.com/copymuse/iReloc/main/docs/icon.png",
        # 资产名形如 iReloc-v<版本>.ipa，每版只有一个 IPA
        "asset_match": "iReloc-",
    },
    {
        "name": "3uFPSync-iOS",
        "bundleIdentifier": "com.sociart.fpsync",
        "developerName": "soci-art",
        "subtitle": "在 iOS 本机导入 3u FairPlay 加密包安装，无需电脑（iOS 17+）",
        "localizedDescription": "3uFPSync-iOS：在 iPhone / iPad 本机导入 3u 的 FairPlay 加密安装包（.3u / .ipa），经内置回环隧道完成授权与安装，无需电脑与 3uTools（iOS 17+；重签需保留 VPN 等 entitlements，免费证书可能无法使用回环隧道）。",
        "kind": "github",
        "repo": "soci-art/3uFPSync-iOS",
        # 图标用仓库 docs/icon.png（与 AppIcon 同图），不用作者头像
        "iconURL": "https://raw.githubusercontent.com/soci-art/3uFPSync-iOS/main/docs/icon.png",
        # 资产名形如 3uFPSync-iOS-<版本>-unsigned.ipa，同 release 另有 entitlements 文件
        "asset_match": "3uFPSync-iOS-",
    },
    {
        "name": "SideKite",
        "bundleIdentifier": "com.zhosix.sidekite",
        "developerName": "zhosix",
        "subtitle": "iOS 端签名工具：多 Apple ID 自动续签、证书签名、JIT 与插件管理（iOS 17+）",
        "localizedDescription": "SideKite：全能、美观、高效的 iOS 端签名工具。多 Apple ID 签名自动续签、证书与批量签名、JIT、插件管理、软件源与文件处理（iOS 17+，未签名 IPA，首次安装需已有签名工具）。",
        "kind": "github",
        "repo": "zhosix/sidekite",
        # 图标为官网 App 图标，托管在本仓库 icons/ 下（上游仓库只有 README，
        # IPA 内图标为 CgBI 优化格式），不用作者头像
        "iconURL": "https://raw.githubusercontent.com/ZEERDEER/livecontainer-source/main/icons/sidekite.png",
        # 资产名形如 SideKite_<版本>.ipa，每版只有一个 IPA
        "asset_match": "SideKite_",
    },
    {
        "name": "LiveContainer+SideStore",
        "bundleIdentifier": "com.kdt.livecontainer",
        "developerName": "hugeBlack",
        "subtitle": "Run iOS apps without actually installing them!",
        "localizedDescription": "Run iOS apps in a container. Nightly build with built-in SideStore.",
        "kind": "github_nightly",
        "repo": "LiveContainer/LiveContainer",
        # 图标用官方 App 图标，不用作者头像
        "iconURL": "https://raw.githubusercontent.com/LiveContainer/LiveContainer/main/screenshots/AppIcon1024.png",
        # 一体版资产名固定，区别于本体版 LiveContainer.ipa
        "asset_match": "LiveContainer+SideStore.ipa",
    },
    {
        "name": "jinsb",
        "bundleIdentifier": "com.34306.jinsb",
        "developerName": "34306",
        "subtitle": "SpringBoard tweak injection for iOS 27",
        "localizedDescription": "A random injection tool for SpringBoard and apps. Does not work in LiveContainer; install the IPA directly with a signing tool that keeps arm64e.",
        "kind": "github",
        "repo": "34306/jinsb",
        "iconURL": "https://raw.githubusercontent.com/34306/jinsb/main/jinsb/Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png",
    },
]


OFFICIAL_SOURCES = [
    # WQ Files
    "https://raw.githubusercontent.com/kolbicz/WQFiles/main/source.json",
    # Erosion-CN
    "https://raw.githubusercontent.com/Kianuni/Erosion-CN/main/apps.json",
    # Andarium (Kernarium)
    "https://raw.githubusercontent.com/imxieyi/Kernarium/main/sideload/source.json",
    # SideInstaller (+ Nightflix)
    "https://raw.githubusercontent.com/FrizzleM/SideInstaller/main/frizzlem.json",
    # Swipt (nightly)
    "https://github.com/swipt-automation/swipt/releases/download/nightly/altstore.json",
]

# 18+ 内容不收录（2026-12-17 用户要求）。已移除的条目即使被官方源
# 同步或旧条目保留逻辑带回，也会在写入 apps.json 前被过滤掉。
BLOCKED_BUNDLE_IDS = {
    "com.hentaipark.hentaiPark",  # HentaiPark，成人内容聚合
    "com.ios151.insav",  # INSAV，成人视频客户端
}


def http_get(url, headers=None):
    req = urllib.request.Request(url, headers=headers or {})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def fetch_official(url):
    data = json.loads(http_get(url, {"User-Agent": "Mozilla/5.0"}))
    return data.get("apps", [])


def github_latest(repo, tag_regex=None, asset_match=None):
    token = os.environ.get("GITHUB_TOKEN", "")
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.loads(http_get(f"https://api.github.com/repos/{repo}/releases/latest", headers))
    tag = data["tag_name"]
    version = tag[1:] if tag.startswith("v") else tag
    build = None
    if tag_regex:
        m = re.search(tag_regex, tag)
        if m:
            version = m.group(1)
            build = m.group(2) if m.lastindex and m.lastindex >= 2 else None
    ipas = [a for a in data["assets"] if a["name"].lower().endswith(".ipa")]
    if asset_match:
        ipas = [a for a in ipas if asset_match in a["name"]]
    ipa = ipas[0]
    return {
        "version": version,
        "buildVersion": build,
        "versionDate": (data.get("published_at") or "")[:10],
        "downloadURL": ipa["browser_download_url"],
        "size": ipa["size"],
        "versionDescription": (data.get("body") or "")[:2000],
    }


def github_nightly(repo, asset_match=None):
    # Rolling "nightly" tag: the tag never changes, assets are replaced
    # in place, so version/size/date must be re-read from the release.
    token = os.environ.get("GITHUB_TOKEN", "")
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.loads(
        http_get(f"https://api.github.com/repos/{repo}/releases/tags/nightly", headers)
    )
    body = data.get("body") or ""
    # Version is not in the release notes; the official nightly source
    # JSON asset carries it (same version for both IPA variants).
    src_asset = next(
        (a for a in data["assets"] if a["name"] == "apps_nightly.json"), None
    )
    if not src_asset:
        raise RuntimeError("apps_nightly.json asset not found in nightly release")
    src = json.loads(http_get(src_asset["browser_download_url"]))
    version = src["apps"][0]["version"]
    ipas = [a for a in data["assets"] if a["name"].lower().endswith(".ipa")]
    if asset_match:
        ipas = [a for a in ipas if asset_match in a["name"]]
    ipa = ipas[0]
    return {
        "version": version,
        "buildVersion": None,
        "versionDate": (data.get("published_at") or "")[:10],
        "downloadURL": ipa["browser_download_url"],
        "size": ipa["size"],
        "versionDescription": body[:2000],
    }


def twoyi_latest():
    html = http_get("https://twoyi.app/ios/", {"User-Agent": "Mozilla/5.0"}).decode("utf-8", "replace")
    m = re.search(r'https://dl\.twoyi\.ai/[^\s"\'<>]+\.ipa', html)
    if not m:
        raise RuntimeError("twoyi IPA link not found on twoyi.app/ios/")
    url = m.group(0)
    fn = url.rsplit("/", 1)[-1]
    vm = re.search(r'twoyi_([\d.]+)_(\d+)\.ipa', fn)
    if not vm:
        raise RuntimeError(f"cannot parse version from {fn}")
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        size = int(r.headers.get("Content-Length") or 0)
    return {
        "version": vm.group(1),
        "buildVersion": vm.group(2),
        "versionDate": date.today().isoformat(),
        "downloadURL": url,
        "size": size,
        "versionDescription": "",
    }


def load_existing():
    try:
        with open(OUT) as f:
            return {a["bundleIdentifier"]: a for a in json.load(f).get("apps", [])}
    except Exception:
        return {}


def main():
    old = load_existing()
    apps = []
    for cfg in APPS:
        kind = cfg["kind"]
        try:
            if kind == "github":
                info = github_latest(cfg["repo"], cfg.get("tag_regex"), cfg.get("asset_match"))
            elif kind == "github_nightly":
                info = github_nightly(cfg["repo"], cfg.get("asset_match"))
            else:
                info = twoyi_latest()
        except Exception as e:
            print(f"WARN {cfg['name']}: {e}; keeping previous entry")
            if cfg["bundleIdentifier"] in old:
                kept = old[cfg["bundleIdentifier"]]
                # Kept entries still pick up config-side fixes (e.g. icon).
                if cfg.get("iconURL"):
                    kept["iconURL"] = cfg["iconURL"]
                apps.append(kept)
            continue
        entry = {
            "name": cfg["name"],
            "bundleIdentifier": cfg["bundleIdentifier"],
            "developerName": cfg["developerName"],
            "subtitle": cfg["subtitle"],
            "localizedDescription": cfg["localizedDescription"],
            # AltStore/SideStore treat iconURL as required; missing it makes
            # the whole source fail to decode ("unable to add source").
            # Upstream owner's GitHub avatar is a stable URL.
            "iconURL": cfg.get("iconURL") or "https://github.com/{}.png?size=256".format(
                cfg["repo"].split("/")[0] if cfg.get("repo") else cfg["developerName"]
            ),
            "version": info["version"],
            "versionDate": info["versionDate"],
            "versionDescription": info.get("versionDescription", ""),
            "downloadURL": info["downloadURL"],
            "size": info["size"],
            "versions": [
                {
                    "version": info["version"],
                    "date": info["versionDate"],
                    "localizedDescription": info.get("versionDescription", ""),
                    "downloadURL": info["downloadURL"],
                    "size": info["size"],
                }
            ],
        }
        if info.get("buildVersion"):
            entry["buildVersion"] = info["buildVersion"]
            entry["versions"][0]["buildVersion"] = info["buildVersion"]
        apps.append(entry)
        print(f"OK {cfg['name']}: {info['version']} ({info['downloadURL']})")

    # Merge in apps from official sources (mirrored verbatim).
    auto_ids = {a["bundleIdentifier"] for a in apps}
    old_official = [a for bid, a in old.items() if bid not in auto_ids]
    official_apps = []
    official_failed = False
    for url in OFFICIAL_SOURCES:
        try:
            got = fetch_official(url)
            print(f"OK official {url}: {len(got)} apps")
            official_apps.extend(got)
        except Exception as e:
            official_failed = True
            print(f"WARN official {url}: {e}; keeping previous entries")
    seen = set()
    merged = []
    for a in apps + official_apps:
        bid = a.get("bundleIdentifier")
        if bid in seen:
            continue
        seen.add(bid)
        merged.append(a)
    if official_failed:
        for a in old_official:
            if a["bundleIdentifier"] not in seen:
                seen.add(a["bundleIdentifier"])
                merged.append(a)
    apps = merged

    # 18+ 条目一律过滤，不进源。
    apps = [a for a in apps if a.get("bundleIdentifier") not in BLOCKED_BUNDLE_IDS]

    # Normalize every entry (direct + merged official) to the AltStore /
    # SideStore source spec so the same apps.json works in LiveContainer,
    # AltStore and SideStore: iconURL and localizedDescription are
    # required keys there, and one bad entry rejects the whole source.
    for a in apps:
        if not a.get("iconURL"):
            dl = a.get("downloadURL") or (a.get("versions") or [{}])[0].get("downloadURL", "")
            m = re.search(r"github\.com/([^/]+)/", dl or "")
            owner = m.group(1) if m else "ZEERDEER"
            a["iconURL"] = f"https://github.com/{owner}.png?size=256"
        if not a.get("localizedDescription"):
            a["localizedDescription"] = a.get("subtitle") or a.get("name", "")

    src = {
        "name": "ZEERDEER",
        "identifier": "com.zeerdeer.livecontainer.source",
        "subtitle": "自用自动更新源",
        "description": "全部应用的自动更新源：每天同步官方源并检查上游新版本。",
        "website": "https://github.com/ZEERDEER/livecontainer-source",
        "iconURL": "https://github.com/ZEERDEER.png?size=256",
        "apps": apps,
    }
    with open(OUT, "w") as f:
        json.dump(src, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"wrote {OUT} with {len(apps)} apps")


if __name__ == "__main__":
    main()
