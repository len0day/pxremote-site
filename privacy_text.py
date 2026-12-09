# -*- coding: utf-8 -*-
"""三语隐私政策正文（2026-12-09 重写）。

⚠️ 之前 en/ 与 ja/ 的页面**正文根本没翻译**（还是中文）→ 这里给出三语正文，
由 gen_privacy.py 生成三份页面。

内容依据（App 代码为准）：
· 无开发者服务器 / 无追踪 SDK → 无开发者服务器 / 无追踪 SDK
· 配置只在本机 → 默认只存本机；**开启 iCloud 同步（专业版权益）后**，画质偏好与主机列表
  写入用户自己的 iCloud 私有空间（NSUbiquitousKeyValueStore），开发者无法读取
· 端口转发向导会查询公网 IP（ifconfig.me / ipify）→ 如实说明
"""

ZH = {
    "h1": "隐私政策",
    "date": "最后更新：2026-12-09",
    "sections": [
        ("中文", [
            "PX Remote 不收集、不存储、不上传任何用户数据。",
            "本 App 不含任何开发者运营的服务器；串流通信是**你的设备与你自己家中 PS5 主机之间的直连**（局域网或自建隧道）。",
            "端口转发向导会向 ifconfig.me / ipify 查询一次你的**公网 IP**（仅用于回填外网地址）；PSN 互联网串流会连接索尼的服务器。",
            "本 App 不包含追踪、广告或分析 SDK。",
            "本 App 收集的配置信息（画质设置、手柄布局等）**默认只保存在你设备本地的沙盒内**；你开启 iCloud 同步（专业版权益）后，画质偏好与主机列表会写入**你自己的 iCloud 私有空间**，开发者无法读取。",
            "截图与录像仅保存在你设备本地，保存到相册的操作需你主动确认。",
            "连接 PSN 账号进行互联网串流时，凭据仅保存在你设备本地，用于与索尼服务器建立连接，开发者无法接触。",
            "若你通过 TestFlight 反馈崩溃日志或意见，相关内容仅用于修复问题。",
        ]),
        ("English", [
            "PX Remote collects, stores, and uploads no user data.",
            "This app operates no developer-run servers; streaming traffic is a **direct connection between your device and your own PS5 console** (LAN or your own tunnel).",
            "The port-forwarding wizard asks ifconfig.me / ipify for your **public IP address** once (only to fill in the external address); PSN internet streaming connects to Sony's servers.",
            "The app contains no tracking, advertising, or analytics SDKs.",
            "Configuration (streaming settings, controller layout) is **stored only in the app's local sandbox on your device** by default; if you turn on iCloud sync (a Pro feature), picture preferences and your console list are written to **your own private iCloud space**, which the developer cannot read.",
            "Screenshots and recordings are saved locally on your device only.",
            "Credentials used for PSN internet streaming are stored locally on your device and used solely to establish a connection with Sony's servers; the developer has no access to them.",
            "Crash logs or feedback submitted via TestFlight are used only to fix issues.",
        ]),
    ],
    "contact": "联系方式：可通过 <a href=\"mailto:len0day@gmail.com\">len0day@gmail.com</a> 联系，或在 App 内「支持」页导出诊断日志。",
}

EN = {
    "h1": "Privacy Policy",
    "date": "Last updated: 2026-12-09",
    "sections": [
        ("English", [
            "PX Remote collects, stores, and uploads no user data.",
            "This app operates no developer-run servers; streaming traffic is a **direct connection between your device and your own PS5 console** (LAN or your own tunnel).",
            "The port-forwarding wizard asks ifconfig.me / ipify for your **public IP address** once (only to fill in the external address); PSN internet streaming connects to Sony's servers.",
            "The app contains no tracking, advertising, or analytics SDKs.",
            "Configuration (streaming settings, controller layout) is **stored only in the app's local sandbox on your device** by default; if you turn on iCloud sync (a Pro feature), picture preferences and your console list are written to **your own private iCloud space**, which the developer cannot read.",
            "Screenshots and recordings are saved locally on your device only.",
            "Credentials used for PSN internet streaming are stored locally on your device and used solely to establish a connection with Sony's servers; the developer has no access to them.",
            "Crash logs or feedback submitted via TestFlight are used only to fix issues.",
        ]),
        ("中文", [
            "PX Remote 不收集、不存储、不上传任何用户数据。",
            "本 App 不含任何开发者运营的服务器；串流通信是**你的设备与你自己家中 PS5 主机之间的直连**（局域网或自建隧道）。",
            "端口转发向导会向 ifconfig.me / ipify 查询一次你的**公网 IP**（仅用于回填外网地址）；PSN 互联网串流会连接索尼的服务器。",
            "本 App 不包含追踪、广告或分析 SDK。",
            "本 App 收集的配置信息（画质设置、手柄布局等）**默认只保存在你设备本地的沙盒内**；你开启 iCloud 同步（专业版权益）后，画质偏好与主机列表会写入**你自己的 iCloud 私有空间**，开发者无法读取。",
            "截图与录像仅保存在你设备本地，保存到相册的操作需你主动确认。",
            "连接 PSN 账号进行互联网串流时，凭据仅保存在你设备本地，用于与索尼服务器建立连接，开发者无法接触。",
            "若你通过 TestFlight 反馈崩溃日志或意见，相关内容仅用于修复问题。",
        ]),
    ],
    "contact": "Contact: <a href=\"mailto:len0day@gmail.com\">len0day@gmail.com</a>, or export diagnostic logs from the in-app Support page.",
}

JA = {
    "h1": "プライバシーポリシー",
    "date": "最終更新：2026-12-09",
    "sections": [
        ("日本語", [
            "PX Remote はユーザーデータを収集・保存・送信しません。",
            "このアプリに開発者運営のサーバはありません。配信通信は**あなたの端末と自宅の PS5 ホストとの直接接続**です（LAN または自前のトンネル）。",
            "ポート転送ウィザードは ifconfig.me / ipify に一度だけ**グローバル IP**を問い合わせます（外部アドレスの自動入力のため）。PSN インターネットストリーミングはソニーのサーバーに接続します。",
            "トラッキング・広告・アナリティクス SDK は含まれていません。",
            "このアプリが保存する設定情報（画質設定、コントローラ配置など）は**既定では端末のローカルサンドボックス内だけ**に保管されます。iCloud 同期（Pro 機能）を有効にした場合、画質設定とホスト一覧は**ご自身の iCloud プライベート領域**に書き込まれ、開発者が読み取ることはできません。",
            "スクリーンショットと録画は端末内にのみ保存され、写真ライブラリへの保存は使用者による明示的な操作が必要です。",
            "PSN アカウントでインターネットストリーミングを行う際の認証情報は端末内にのみ保存され、ソニーサーバーとの接続にのみ使用されます。開発者がアクセスすることはありません。",
            "TestFlight からクラッシュログやご意見を送っていただいた場合、その内容は問題の修正にのみ使用します。",
        ]),
        ("English", [
            "PX Remote collects, stores, and uploads no user data.",
            "This app operates no developer-run servers; streaming traffic is a **direct connection between your device and your own PS5 console** (LAN or your own tunnel).",
            "The port-forwarding wizard asks ifconfig.me / ipify for your **public IP address** once (only to fill in the external address); PSN internet streaming connects to Sony's servers.",
            "The app contains no tracking, advertising, or analytics SDKs.",
            "Configuration (streaming settings, controller layout) is **stored only in the app's local sandbox on your device** by default; if you turn on iCloud sync (a Pro feature), picture preferences and your console list are written to **your own private iCloud space**, which the developer cannot read.",
            "Screenshots and recordings are saved locally on your device only.",
            "Credentials used for PSN internet streaming are stored locally on your device and used solely to establish a connection with Sony's servers; the developer has no access to them.",
            "Crash logs or feedback submitted via TestFlight are used only to fix issues.",
        ]),
    ],
    "contact": "お問い合わせ：<a href=\"mailto:len0day@gmail.com\">len0day@gmail.com</a> まで、またはアプリ内「サポート」ページから診断ログを書き出してください。",
}
