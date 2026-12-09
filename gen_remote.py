#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 App 内「连接外网向导」的详细内容写进 pxremote-site 的 remote.html（zh / en / ja）。

单一来源（避免网站文案与 App 文案跑偏）：
  · routeB/PS5Tool/PS5Tool/AppSettings.swift  → home.remote.setup.* / home.remote.detect.*
  · routeB/PS5Tool/PS5Tool/HelpDocuments.swift → 外网访问 / Tailscale 自动配置 帮助文章

用法：python3 gen_remote.py [routeB 仓库根路径]
默认 routeB 路径 = ../routeB（相对本站仓库）
"""
import io, os, re, sys, json

SITE = os.path.dirname(os.path.abspath(__file__))
ROUTE_B = sys.argv[1] if len(sys.argv) > 1 else os.path.join(SITE, "..", "routeB")
APP = os.path.join(ROUTE_B, "PS5Tool", "PS5Tool")

LANGS = {"zh": ("remote.html", ""), "en": ("en/remote.html", "en/"), "ja": ("ja/remote.html", "ja/")}


# ────────────────────────────── 抽取 App 文案 ──────────────────────────────
def extract_settings():
    path = os.path.join(APP, "AppSettings.swift")
    lines = io.open(path, encoding="utf-8").read().split("\n")
    starts = {}
    for i, l in enumerate(lines):
        t = l.strip()
        if t.startswith('"en": ['):
            starts["en"] = i
        elif t.startswith('"ja": ['):
            starts["ja"] = i
    zh_start = next(i for i, l in enumerate(lines[: starts["en"]]) if l.strip().startswith('"zh": ['))
    bounds = {"zh": (zh_start, starts["en"]), "en": (starts["en"], starts["ja"]),
              "ja": (starts["ja"], len(lines))}
    pat = re.compile(r'\s*"(home\.remote\.setup[^"]*|home\.remote\.detect[^"]*|err\.tailnet_unsupported)"'
                     r'\s*:\s*"(.*)"\s*,?\s*$')
    out = {}
    for lang, (a, b) in bounds.items():
        d = {}
        for l in lines[a:b]:
            m = pat.match(l)
            if m:
                d[m.group(1)] = m.group(2).replace('\\"', '"').replace("\\n", "\n")
        out[lang] = d
    return out


def extract_help():
    path = os.path.join(APP, "HelpDocuments.swift")
    src = io.open(path, encoding="utf-8").read()
    out = {}
    for lang, suffix in (("zh", "ZH"), ("en", "EN"), ("ja", "JA")):
        def grab(name):
            # Swift 多行字符串：按**收尾三引号的缩进**统一去掉每行的前导缩进
            m = re.search(r'static let %s%s = """(.*?)\n(\s*)"""' % (name, suffix), src, re.S)
            if not m:
                return ""
            body, indent = m.group(1), m.group(2)
            lines = [(l[len(indent):] if l.startswith(indent) else l.lstrip())
                     for l in body.split("\n")]
            return "\n".join(lines)
        out[lang] = {"remote": grab("remote"), "tailscale": grab("tailscaleSetup")}
    return out


# ────────────────────────────── 文本工具 ──────────────────────────────
def esc(t):
    t = (t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
          .replace('"', "&quot;"))
    # App 里是 markdown 粗体 → 网页用 <b>
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return t


def strip_num(line):
    """去掉行首的「1. 」这类序号（网页用 CSS 计数器编号）。"""
    out = line.strip()
    out = re.sub(r"^\d+[\.\)]\s*", "", out)
    out = re.sub(r"^[a-zA-Z][\.\)]\s*", "", out)
    return out.strip()


def join_wrapped(lines):
    """把缩进更深的续行并到上一行（Swift 多行字符串里是硬折行）。

    基准缩进 = 所有非空行的最小缩进；比基准更深的是续行。
    """
    lines = [l for l in lines if l.strip()]
    if not lines:
        return []
    base = min(len(l) - len(l.lstrip()) for l in lines)
    out = []
    for l in lines:
        indent = len(l) - len(l.lstrip())
        s = l.strip()
        if out and indent > base:
            out[-1] = out[-1].rstrip() + " " + s
        else:
            out.append(s)
    return out


def parse_device(text):
    """设备步骤 → (步骤列表, 注意列表)。"""
    steps, notes = [], []
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue
        m = re.match(r"^(\d+)\.\s*(.*)$", line)
        if m:
            steps.append(m.group(2).strip())
        else:
            notes.append(line)
    return steps, notes


def steps_html(items, cls="steps"):
    lis = "".join('<div class="step"><div class="st">%s</div></div>' % esc(i) for i in items)
    return '<div class="%s">%s</div>' % (cls, lis)


def bullets_html(items):
    lis = "".join("<li>%s</li>" % esc(i) for i in items)
    return '<ul class="bullets">%s</ul>' % lis


def para_html(text, cls="gp"):
    """一段多行文本 → 多个 <p>（按空行分段）。"""
    blocks = [b.strip() for b in re.split(r"\n\s*\n", text.strip()) if b.strip()]
    return "".join('<p class="%s">%s</p>' % (cls, esc(b).replace("\n", "<br>")) for b in blocks)


def section(text, start, end):
    """从一段文字里截取 [start, end) 之间。

    ⚠️ **不能 lstrip** —— 每行的缩进是「续行 / 新条目」的信号，
    去掉首行缩进会让后面的行全被当成续行合并。
    """
    i = text.find(start)
    if i < 0:
        return ""
    j = text.find(end, i + len(start)) if end else -1
    return text[i + len(start): j if j > 0 else len(text)].rstrip()


def numbered(text):
    """把「1. xxx」的多行文本拆成条目（去掉序号；缩进的续行并入上一条）。"""
    return [strip_num(l) for l in join_wrapped(text.split("\n"))]


def bulleted(text):
    out = []
    for l in join_wrapped(text.split("\n")):
        m = re.match(r"^[•·]\s*(.+)$", l)
        if m:
            out.append(m.group(1).strip())
    return out


# ────────────────────────────── 页面文案（各语言） ──────────────────────────────
UI = {
 "zh": {
   "wiz_intro": "App 里的配置向导",
   "wiz_intro_sub": "主页 → 主机卡片右上角「⋯」→ 外网地址（远程畅玩）→ 点「检测主机的接入地址」。检测不到就点「怎么配置？打开向导」，向导会一步步带你走完，最后还会带你实测一次。",
   "steps_title": "PX Remote 内置向导",
   "steps_sub": "在向导的第一页选一种：",
   "ts_detect_title": "自动检测地址（主机端已配置时）",
   "ts_manual_title": "手动配置：挑一台常开设备转发",
   "ts_manual_sub": "家里没有能一直开着的设备、或者不想在主机上装东西时，走这条。",
   "device_title": "8 种转发设备 · 完整步骤",
   "device_sub": "向导会按你用的设备给具体步骤与命令。",
   "approve_title": "去后台批准这条路由（所有设备都一样，也是最容易漏的一步）",
   "approve_link": "打开 Tailscale 后台的设备页",
   "verify_title": "填 PS5 的局域网地址，然后实测",
   "verify_note": "实测前请先关掉 Wi-Fi、只用蜂窝数据 —— 在家测通不算数（那走的是家里网络，不是隧道）。",
   "verify_ok": "连通了！转发配置正确，外网地址已自动填好（就是 PS5 的局域网地址）。",
   "pf_title": "向导里的四步",
   "pf_sub": "向导会顺手帮你查公网 IP、验证转发是否生效。",
   "pf_check_title": "验证转发是否生效",
   "pf_check_ok": "已连上 你的公网 IP:9295 —— 端口转发已经生效。",
   "pf_check_note": "检测只验证 TCP 9295 能不能建连；UDP 端口没法这样验证，请按上面的列表全部转发。",
   "psn_title": "向导里的这一步",
   "faq_title": "连不上怎么排查",
   "faq_sub": "按现象对号入座。",
   "faq_items": [
     ("按「检测」没反应", "detect_unreachable"),
     ("提示「主机应答了，但它还没有加入接入网络」", "detect_notFound"),
     ("填好地址还是连不上", "ts_faq"),
     ("端口转发检测说连不上 9295", "pf_closed"),
     ("实测连不上", "verify_fail"),
   ],
   "chip": "App 内配置向导",
   "toc_faq": "连不上怎么排查",
   "ip_ph": "你的公网 IP",
 },
 "en": {
   "wiz_intro": "The setup wizard inside the app",
   "wiz_intro_sub": "Home → the \"⋯\" at the top right of the console card → Remote address (remote play) → tap \"Detect the console's address\". If nothing is found, tap \"How to set this up?\" — the wizard walks you through it and ends with a real test.",
   "steps_title": "PX Remote setup wizard",
   "steps_sub": "Pick one on the wizard's first page:",
   "ts_detect_title": "Detecting the address (when the console side is set up)",
   "ts_manual_title": "Manual setup: pick an always-on device to forward for you",
   "ts_manual_sub": "Use this when you have no always-on device at home, or you don't want to install anything on the console.",
   "device_title": "8 forwarding devices, step by step",
   "device_sub": "The wizard gives you the exact steps and commands for the device you use.",
   "approve_title": "Approve the route in the admin console (same for every device — and the step people forget)",
   "approve_link": "Open the device list in the Tailscale admin console",
   "verify_title": "Enter the console's LAN address, then test it",
   "verify_note": "Turn off Wi-Fi and use cellular data before testing — a successful test at home does not count (that goes over your home network, not the tunnel).",
   "verify_ok": "Connected! The forwarding is correct and the external address has been filled in automatically (it is the console's LAN address).",
   "pf_title": "The wizard's four steps",
   "pf_sub": "The wizard also looks up your public IP and checks whether the forwarding works.",
   "pf_check_title": "Check that the forwarding works",
   "pf_check_ok": "Connected to your public IP:9295 — the port forwarding is in place.",
   "pf_check_note": "The check only verifies that a TCP connection to 9295 can be made; UDP ports cannot be checked this way, so forward all of the ports listed above.",
   "psn_title": "This step in the wizard",
   "faq_title": "If it does not connect",
   "faq_sub": "Match your symptom below.",
   "faq_items": [
     ("Nothing happens when I tap detect", "detect_unreachable"),
     ("\"The console answered, but it is not on your private network yet\"", "detect_notFound"),
     ("It still does not connect after filling in the address", "ts_faq"),
     ("The port-forward check cannot reach 9295", "pf_closed"),
     ("The real test fails", "verify_fail"),
   ],
   "chip": "Setup wizard in-app",
   "toc_faq": "If it does not connect",
   "ip_ph": "your public IP",
 },
 "ja": {
   "wiz_intro": "App 内の設定ウィザード",
   "wiz_intro_sub": "ホーム → 本体カードの右上「⋯」→ 外部アドレス（リモートプレイ）→「ホストのアドレスを検出」をタップ。検出できない場合は「設定方法を開く」から、ウィザードが手順どおり案内し、最後に実測まで行います。",
   "steps_title": "PX Remote 設定ウィザード",
   "steps_sub": "ウィザードの最初の画面で 1 つ選んでください：",
   "ts_detect_title": "アドレスの自動検出（ホスト側が設定済みの場合）",
   "ts_manual_title": "手動設定：常時起動している端末を転送役にする",
   "ts_manual_sub": "家に常時起動の端末がないとき、またはホストに何も入れたくないときに使います。",
   "device_title": "転送役 8 種類 · 手順",
   "device_sub": "ウィザードがお使いの端末ごとの手順とコマンドを出します。",
   "approve_title": "管理画面でルートを承認（どの端末でも同じです。最も忘れやすい工程）",
   "approve_link": "Tailscale 管理画面の機器一覧を開く",
   "verify_title": "本体の LAN アドレスを入れて実測",
   "verify_note": "実測の前に Wi-Fi を切ってモバイル通信にしてください。家での成功は意味がありません（家のネットワークを通るためで、トンネルではありません）。",
   "verify_ok": "接続できました！転送の設定は正しく、外部アドレスは自動で入力されました（本体の LAN アドレスです）。",
   "pf_title": "ウィザードの 4 ステップ",
   "pf_sub": "ウィザードは公開 IP の取得と転送の有効確認も行います。",
   "pf_check_title": "転送が有効か確認する",
   "pf_check_ok": "あなたの公開 IP:9295 に接続できました —— ポート転送は有効です。",
   "pf_check_note": "確認できるのは TCP 9295 への接続可否だけです。UDP ポートはこの方法では確認できないため、上記のリストをすべて転送してください。",
   "psn_title": "ウィザードのこのステップ",
   "faq_title": "接続できないときの確認",
   "faq_sub": "症状に合う項目を見てください。",
   "faq_items": [
     ("「検出」を押しても反応しない", "detect_unreachable"),
     ("「ホストは応答しましたが、まだネットワークに参加していません」と表示される", "detect_notFound"),
     ("アドレスを入力しても接続できない", "ts_faq"),
     ("ポート転送の確認で 9295 に接続できない", "pf_closed"),
     ("実測で接続できない", "verify_fail"),
   ],
   "chip": "App 内設定ウィザード",
   "toc_faq": "接続できないとき",
   "ip_ph": "あなたの公開 IP",
 },
}

DEVICES = ["appleTV", "glinet", "windows", "mac", "synology", "qnap", "linux", "openwrt"]

HELP_CUT = {
 "zh": dict(remote_steps=("三步开始", "三种连接方式"),
            remote_methods=("三种连接方式（向导里可以选）", "怎么选"),
            ts_two=("先分清两种做法", "自动配置 Tailscale 方法"),
            ts_detect=("一、自动检测（推荐）", "常见问题"),
            ts_faq=("常见问题", "小提示")),
 "en": dict(remote_steps=("Three steps to start", "Three ways to connect"),
            remote_methods=("Three ways to connect (you pick one in the wizard)", "Which one?"),
            ts_two=("Two different ways", "Setting up Tailscale automatically"),
            ts_detect=("1. Auto detect (recommended)", "Common questions"),
            ts_faq=("Common questions", "Note:")),
 "ja": dict(remote_steps=("3 ステップで始めます", "3 つの接続方法"),
            remote_methods=("3 つの接続方法（ウィザードで選択）", "どちらを選ぶか"),
            ts_two=("二つの方法の違い", "Tailscale の自動設定方法"),
            ts_detect=("1. 自動検出（推奨）", "よくある質問"),
            ts_faq=("よくある質問", "お知らせ")),
}


# ────────────────────────────── 生成内容 ──────────────────────────────
def build_blocks(lang, S, H):
    U = UI[lang]
    cut = HELP_CUT[lang]
    remote, ts = H["remote"], H["tailscale"]
    ip_ph = U["ip_ph"]

    def g(key):
        """取文案；App 里没有这个键 → 空串（GUI 设备没有命令行就是这种情况）。"""
        return S.get(key, "")

    # ── s01：向导入口 ──
    steps_txt = section(remote, *cut["remote_steps"])
    s01 = ""
    if steps_txt:
        items = numbered(steps_txt)
        s01 += ('<h3 class="wh3">%s</h3><p class="gp">%s</p>%s'
                % (esc(U["wiz_intro"]), esc(U["wiz_intro_sub"]), steps_html(items)))

    # ── s02：Tailscale 详细 ──
    methods_txt = section(remote, *cut["remote_methods"])
    s02 = ('<details class="acc inner"><summary class="wh3">%s</summary>'
           '<p class="gp">%s</p>' % (esc(U["steps_title"]), esc(U["steps_sub"])))
    if methods_txt:
        s02 += bullets_html(bulleted(methods_txt))

    detect_txt = section(ts, *cut["ts_detect"])
    if detect_txt:
        s02 += '<h3 class="wh3">%s</h3>' % esc(U["ts_detect_title"])
        for raw in re.split(r"\n\s*\n", detect_txt):
            if not raw.strip():
                continue
            # ⚠️ **不要 strip 整块** —— 缩进是「续行」的信号，strip 掉就分不出步骤了
            raw_lines = [l for l in raw.split("\n") if l.strip()]
            head = None
            # 「二、手动填写」/「2. Type it in」这类小标题 → 单独一行
            m2 = re.match(r"^(\s*)([一二三四五六]、|\d+[\.\)])\s*(.+)$", raw_lines[0])
            if (len(raw_lines) > 1 and m2 and len(m2.group(3)) < 40
                    and not m2.group(3).rstrip().endswith(("；", "。", ";", "."))):
                head = m2.group(3).strip()
                raw_lines = raw_lines[1:]
            lines = join_wrapped(raw_lines)
            if head:
                s02 += '<h4 class="wh4">%s</h4>' % esc(head)
            if lines and re.match(r"^\s*(\d+[\.\)]|[a-zA-Z][\.\)])", lines[0]):
                s02 += steps_html([strip_num(l) for l in lines])
            else:
                s02 += para_html("\n".join(lines))

    two_txt = section(ts, *cut["ts_two"])
    if two_txt:
        s02 += '<h3 class="wh3">%s</h3>' % esc(U["ts_manual_title"])
        s02 += '<p class="gp">%s</p>' % esc(U["ts_manual_sub"])
        s02 += bullets_html(bulleted(two_txt))

    s02 += '</details>'          # 收掉「内置向导」折叠块
    # 8 种设备
    s02 += '<h3 class="wh3">%s</h3><p class="gp">%s</p>' % (esc(U["device_title"]), esc(U["device_sub"]))
    for dev in DEVICES:
        name = g("home.remote.setup.device.%s" % dev)
        steps_txt, notes = parse_device(g("home.remote.setup.device.steps.%s" % dev))
        cmds = [c.strip() for c in g("home.remote.setup.device.cmds.%s" % dev).split("\n")
                if c.strip() and c.strip() != "home.remote.setup.device.cmds.%s" % dev]
        body = steps_html(steps_txt)
        for c in cmds:
            body += '<pre class="cmd"><code>%s</code></pre>' % esc(c)
        for n in notes:
            body += '<div class="note warn">%s</div>' % esc(n)
        s02 += ('<details class="wizcard"><summary>%s</summary><div class="wbody">%s</div></details>'
                % (esc(name), body))

    # 批准路由
    appr = numbered(g("home.remote.setup.device.approve"))
    if appr:
        s02 += '<h3 class="wh3">%s</h3>' % esc(U["approve_title"])
        s02 += steps_html(appr)
        s02 += ('<p style="margin-top:12px"><a href="https://console.tailscale.com/admin/machines">%s →</a></p>'
                % esc(U["approve_link"]))

    # 实测
    s02 += '<h3 class="wh3">%s</h3>' % esc(U["verify_title"])
    s02 += '<p class="gp">%s</p>' % esc(g("home.remote.setup.verify.ipHint"))
    s02 += '<div class="note warn">%s</div>' % esc(U["verify_note"])
    s02 += '<p class="gp" style="margin-top:12px">%s → %s</p>' % (
        esc(g("home.remote.setup.verify.test")), esc(U["verify_ok"]))
    s02 += '<p class="gp">%s</p>' % esc(g("home.remote.setup.verify.fail"))

    # ── s03：端口转发详细 ──
    s03 = '<h3 class="wh3">%s</h3><p class="gp">%s</p>' % (esc(U["pf_title"]), esc(U["pf_sub"]))
    pf = [g("home.remote.setup.pf.step1"), g("home.remote.setup.pf.step2"),
          g("home.remote.setup.pf.step3"), g("home.remote.setup.pf.step4")]
    s03 += steps_html(pf)
    s03 += '<p class="gp" style="margin-top:12px">%s</p>' % esc(g("home.remote.setup.pf.step2detail"))
    s03 += '<div class="note warn">%s</div>' % esc(g("home.remote.setup.pf.vpnHint"))
    s03 += '<h3 class="wh3">%s</h3>' % esc(U["pf_check_title"])
    s03 += '<p class="gp">%s</p>' % esc(g("home.remote.setup.pf.check").replace("%@", ip_ph))
    s03 += '<p class="gp">%s</p>' % esc(g("home.remote.setup.pf.check.ok").replace("%@", ip_ph))
    s03 += '<div class="note tip">%s</div>' % esc(U["pf_check_note"])
    s03 += '<p class="gp">%s</p>' % esc(g("home.remote.setup.pf.detectHint"))

    # ── s04：PSN ──
    s04 = '<h3 class="wh3">%s</h3>' % esc(U["psn_title"])
    s04 += '<p class="gp">%s</p>' % esc(g("home.remote.setup.psn.hint"))
    s04 += '<p class="gp">%s</p>' % esc(g("home.remote.setup.psn.open"))

    # ── s06：常见问题 ──
    faq = '<h2><span class="no">06</span>%s</h2><p class="gp">%s</p>' % (esc(U["faq_title"]), esc(U["faq_sub"]))
    for q, kind in U["faq_items"]:
        faq += '<h3 class="wh3">%s</h3>' % esc(q)
        if kind == "detect_unreachable":
            faq += '<p class="gp">%s</p>' % esc(g("home.remote.detect.unreachable"))
        elif kind == "detect_notFound":
            faq += '<p class="gp">%s</p>' % esc(g("home.remote.detect.notFound"))
        elif kind == "ts_faq":
            txt = section(ts, *cut["ts_faq"])
            faq += bullets_html(bulleted(txt))
        elif kind == "pf_closed":
            faq += '<p class="gp">%s</p>' % esc(g("home.remote.setup.pf.check.portClosed").replace("%@", ip_ph))
            faq += '<div class="note tip">%s</div>' % esc(U["pf_check_note"])
        elif kind == "verify_fail":
            faq += '<p class="gp">%s</p>' % esc(g("home.remote.setup.verify.fail"))
    return {"s01": s01, "s02": s02, "s03": s03, "s04": s04, "s06": faq}


EXTRA_CSS = """
/* ── App 内「连接外网向导」详情（由 gen_remote.py 注入） ── */
.wizblock{margin-top:30px;padding-top:24px;border-top:1px dashed var(--line)}
.gsec .wh3{font-size:16.5px;margin:24px 0 6px;color:var(--accent2);letter-spacing:.01em}
.gsec .wh3:first-child{margin-top:8px}
details.wizcard{margin-top:12px;border:1px solid var(--line);border-radius:13px;
  background:var(--panel);overflow:hidden}
details.wizcard>summary{cursor:pointer;padding:13px 18px;font-size:15.2px;font-weight:650;
  color:var(--ink);list-style:none;user-select:none}
details.wizcard>summary::-webkit-details-marker{display:none}
details.wizcard>summary::before{content:"\\25B8";color:var(--accent);margin-right:8px}
details.wizcard[open]>summary::before{content:"\\25BE"}
details.wizcard[open]>summary{border-bottom:1px solid var(--line)}
details.wizcard .wbody{padding:16px 18px 18px}
details.wizcard .steps{margin-top:0}
pre.cmd{margin:12px 0 0;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12.8px;
  line-height:1.6;color:#b9e6ff;background:rgba(255,255,255,.05);border:1px solid var(--line);
  border-radius:10px;padding:11px 13px;overflow-x:auto;white-space:pre}
pre.cmd code{font-family:inherit}

/* ── 分段折叠（12-09）：默认收起，点标题展开 ── */
details.acc{margin-top:14px}
details.acc>summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:11px;
  font-size:clamp(19px,2.6vw,25px);font-weight:750;letter-spacing:-.01em;line-height:1.35;
  padding:12px 16px;border:1px solid var(--line);border-radius:var(--r);background:var(--panel);
  transition:border-color .2s,background .2s}
details.acc>summary::-webkit-details-marker{display:none}
details.acc>summary:hover{border-color:var(--accent)}
details.acc>summary::after{content:"展开 ▾";margin-left:auto;font-size:12.5px;font-weight:600;
  color:var(--accent);letter-spacing:.02em;white-space:nowrap}
details.acc[open]>summary{border-radius:var(--r) var(--r) 0 0;border-bottom-color:transparent;
  border-bottom-left-radius:0;border-bottom-right-radius:0;background:var(--panel)}
details.acc[open]>summary::after{content:"收起 ▴"}
details.acc>summary .no{font-size:14px;color:var(--accent);font-weight:700;
  border:1px solid rgba(46,143,255,.3);border-radius:9px;padding:2px 9px;flex:none}
details.acc>summary .wh3{font-size:inherit;font-weight:inherit;color:inherit;margin:0}
details.acc.inner{margin-top:18px}
details.acc.inner>summary{font-size:16.5px;padding:10px 14px;background:rgba(34,211,238,.05);
  border-color:rgba(34,211,238,.2);color:var(--accent2)}
details.acc.inner>summary::after{content:"展开 ▾";font-size:12px}
details.acc.inner[open]>summary::after{content:"收起 ▴"}
details.acc.inner[open]>summary{border-radius:var(--r) var(--r) 0 0;border-bottom-color:transparent}
.gsec>.gp,.sec>*{margin-top:14px}
"""


# ────────────────────────────── 注入 ──────────────────────────────
def inject(path, blocks):
    s = io.open(path, encoding="utf-8").read()
    # 1) 去掉上次注入的块（幂等）
    s = re.sub(r"<!--WIZ:[^>]*?BEGIN-->.*?<!--WIZ:[^>]*?END-->", "", s, flags=re.S)
    # 2) CSS（带标记 → 幂等：每次都用最新的 EXTRA_CSS 替换）
    #    ⚠️ 旧版（无标记）注入的 CSS 在第一次 `</style>` 之前 → 一并清掉
    s = re.sub(r"/\* ── App 内「连接外网向导」详情（由 gen_remote\.py 注入） ── \*/.*?(?=</style>)",
               "", s, flags=re.S)
    s = re.sub(r"<!--WIZ:CSS:BEGIN-->.*?<!--WIZ:CSS:END-->", "", s, flags=re.S)
    s = s.replace("</style>",
                  "<!--WIZ:CSS:BEGIN-->\n" + EXTRA_CSS + "\n<!--WIZ:CSS:END-->\n</style>", 1)
    # 3) 章节内注入
    for sid, html in blocks.items():
        if sid == "s06":
            continue
        marker = '<!--WIZ:%s:BEGIN-->%s<!--WIZ:%s:END-->' % (sid, html, sid)
        pat = re.compile(r'(<section class="gsec" id="%s">)(.*?)(</section>)' % sid, re.S)
        if not pat.search(s):
            print("  !! 找不到章节", sid, "in", path)
            continue
        s = pat.sub(lambda m: m.group(1) + m.group(2) + marker + m.group(3), s, count=1)
    # 4) 追加 s06（在最后一个 section 之后、gnav 之前）
    if "s06" in blocks:
        s = re.sub(r'\s*<section class="gsec" id="s06">.*?</section>', "", s, flags=re.S)
        s06 = ('<section class="gsec" id="s06"><!--WIZ:s06:BEGIN-->%s<!--WIZ:s06:END--></section>'
               % blocks["s06"])
        m = re.search(r'(<section class="gsec" id="s05">.*?</section>)', s, re.S)
        if m:
            s = s[:m.end()] + "\n" + s06 + s[m.end():]
    # 4.5) 每个 section 的正文 → 折叠块（默认收起，点标题展开）
    s = fold_sections(s)
    # 5) 目录加一条
    toc_label = UI[lang_of(path)]["toc_faq"]
    if 'href="#s06"' not in s:
        s = s.replace("</ol>", '<li><a href="#s06">%s</a></li></ol>' % esc(toc_label), 1)
    # 6) hero 加一枚 chip
    chip = UI[lang_of(path)]["chip"]
    if chip not in s:
        s = re.sub(r'(<div class="chips">)', r'\1<span class="chip">%s</span>' % esc(chip), s, count=1)
    io.open(path, "w", encoding="utf-8").write(s)
    print("  ✓ updated", os.path.relpath(path, SITE))


def unwrap_acc(html):
    """拆掉上一轮生成的 <details class="acc">…</details>（只拆外层；acc inner 保留）。

    ⚠️ 用**嵌套计数**配对（里面的 wizcard 也是 details）→ 不能用简单正则。
    """
    out = []
    i = 0
    while True:
        j = html.find('<details class="acc">', i)      # 只认精确的 class
        if j < 0:
            out.append(html[i:])
            break
        out.append(html[i:j])
        open_end = html.index(">", j) + 1
        depth = 0
        k = j
        while k < len(html):
            o = html.find("<details", k)
            c = html.find("</details>", k)
            if c < 0:
                k = len(html)
                break
            if 0 <= o < c:
                depth += 1
                k = o + len("<details")
            else:
                depth -= 1
                k = c + len("</details>")
                if depth == 0:
                    break
        out.append(html[open_end:k - len("</details>")])
        i = k
    return "".join(out)


def fold_sections(html):
    """每个 <section class="gsec"> 的正文包进可折叠块（默认收起）。

    ⚠️ 幂等：既能处理「有 h2」的原始结构，也能修复上一轮留下的
       「只有 summary 没有 details」的状态（重新用 summary 当标题包回去）。
    """
    html = unwrap_acc(html)
    out = []
    pos = 0
    for m in re.finditer(r'<section class="gsec" id="(s\d+)">(.*?)</section>', html, re.S):
        out.append(html[pos:m.start()])
        sid, body = m.group(1), m.group(2)
        h2 = re.search(r"<h2>(.*?)</h2>", body, re.S)
        if h2:
            title, rest = h2.group(1), body[h2.end():]
            # 清掉可能残留的裸 summary（上一轮损坏留下的）
            rest = re.sub(r"^\s*<summary>.*?</summary>", "", rest, flags=re.S)
        else:
            sm = re.search(r"<summary>(.*?)</summary>", body, re.S)
            if not sm:
                out.append(m.group(0))
                pos = m.end()
                continue
            title, rest = sm.group(1), body[sm.end():]
        out.append('<section class="gsec" id="%s"><details class="acc"><summary>%s</summary>%s</details></section>'
                   % (sid, title, rest))
        pos = m.end()
    out.append(html[pos:])
    return "".join(out)


def lang_of(path):
    p = os.path.relpath(path, SITE)
    return "en" if p.startswith("en/") else ("ja" if p.startswith("ja/") else "zh")


def main():
    print("读取 App 文案：", ROUTE_B)
    S = extract_settings()
    H = extract_help()
    for lang, (fname, _) in LANGS.items():
        print("[%s] %s" % (lang, fname))
        blocks = build_blocks(lang, S[lang], H[lang])
        inject(os.path.join(SITE, fname), blocks)


if __name__ == "__main__":
    main()
