#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 pxremote-site 的「功能档位对比」页面（zh / en / ja）。
样式复用 index.html 的 <style>，结构沿用 pairing.html 的页面骨架。"""
import io, re, os, json

ROOT = os.path.dirname(os.path.abspath(__file__))
style = io.open("/tmp/site_style.css", encoding="utf-8").read()

# ── 页面文案 ─────────────────────────────────────────────
# 各档位的实际值：来自 routeB 的填值表（导出为 tiers_data.json）→ 与 App 预设同源
import tiers_labels as TL
DATA = json.load(io.open(os.path.join(ROOT, "tiers_data.json"), encoding="utf-8"))
LABELS = {"zh": {}, "en": TL.EN_LABELS, "ja": TL.JA_LABELS}


def esc(t):
    return (str(t).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def values_tables(tag, d):
    """「各档位的实际值」两张表（画面档位 / 交互体验），档位标题带会员档标签。"""
    cfg = TL.TIERS[tag]
    lab = LABELS[tag]
    # 数据键（永远是填值表里的中文档位名）与显示名分离
    KEYS = {"video": ["低", "中", "高", "超高", "极致"],
            "exp":  ["默认", "轻享", "沉浸", "极致"]}

    OFF = {"zh": "关", "en": "off", "ja": "オフ"}

    def cell(v):
        if v == "NA":
            return '<span class="na">%s</span>' % cfg["na"]
        if v == "true":
            return '<span class="on">✔</span>'
        if v == "false":
            # ⚠️ 用户 2026-12-09：「实际的值是 --」→ 别用破折号，写清楚是「关」
            return '<span class="off">%s</span>' % OFF[tag]
        return esc(v)

    def head(display, keys):
        return "".join('<th>%s<span class="lvtag %s">%s</span></th>' % (dn, tg.lower(), tg)
                       for dn, tg in display)

    def rows(items, display, keys, with_group):
        out = []
        last = None
        for it in items:
            if with_group and it.get("group") and it["group"] != last:
                out.append('<tr class="vgrp"><td colspan="%d">%s</td></tr>'
                           % (len(keys) + 1, esc(TL.GROUPS[tag].get(it["group"], it["group"]))))
                last = it["group"]
            name = it["label"] if tag == "zh" else lab.get(it["key"], it["label"])
            tds = "".join("<td>%s</td>" % cell(it["values"][k]) for k in keys)
            out.append('<tr><td class="vname">%s<small>%s</small></td>%s</tr>' % (esc(name), esc(it["key"]), tds))
        return "".join(out)

    vkeys, ekeys = KEYS["video"], KEYS["exp"]
    vdisp, edisp = cfg["video"], cfg["exp"]
    h = '<h3 class="grp">%s</h3><table class="ft vt"><thead><tr><th style="width:32%%">%s</th>%s</tr></thead><tbody>%s</tbody></table>' % (
        esc(cfg["vh"]), esc(d["colitem"]), head(vdisp, vkeys), rows(DATA["video"], vdisp, vkeys, False))
    h += '<h3 class="grp">%s</h3><table class="ft vt"><thead><tr><th style="width:32%%">%s</th>%s</tr></thead><tbody>%s</tbody></table>' % (
        esc(cfg["eh"]), esc(d["colitem"]), head(edisp, ekeys), rows(DATA["exp"], edisp, ekeys, True))
    return h


L = {
"zh": {
 "file": "tiers.html", "dir": "",
 "title": "PX Remote — 功能与档位对比",
 "desc": "免费版 / 青春版 / 专业版 的完整功能差别：画质档位、交互体验、每一项的默认值都列在这里。",
 "nav": [("功能与档位", "tiers.html"), ("买断制定价", "index.html#pricing"),
         ("教程", "index.html#guide"), ("常见问题", "index.html#faq"), ("隐私", "privacy.html")],
 "kicker": "PLANS & PRESETS", "h1": "功能与档位对比",
 "lead": "三档买断，功能逐项写清楚。往下能看到「画面档位」与「交互体验」两套预设，以及每一项在各档位的默认值。",
 "sec1k": "TIERS", "sec1h": "三档会员，功能逐项对照",
 "sec1p": "没有订阅。三档都是一次买断、永久使用；付费前免费档就能在局域网完整串流（30 帧 / 8 Mbps），外网功能需升级。",
 "tiers": [
  ("免费版", "¥0 · 永久可用", False, [
    "720p / 1080p · 30 帧基础串流（画面档位：低 / 中）",
    "虚拟手柄（全按键 + 触摸板）",
    "截图 / 录像 · 串流定格",
    "PSN 可选（iPhone/iPad/Mac 可登录也可不登录；Apple TV 不需要 PSN 登录）· 自动发现主机 · 一键配对",
    "交互体验：默认档",
  ]),
  ("青春版 Lite", "非消耗型买断 · <b>App 内显示价格</b>", False, [
    "1080p · 60 帧 + 高码率（画面档位：高）",
    "画面增强 · 锐利像素 · 画质风格（鲜艳 / 电影）",
    "外网远程：外网地址 / PSN 互联网 / 云唤醒",
    "虚拟手柄布局自定义 · 紧凑按键 · 悬浮摇杆",
    "体感与方向（开关 / 轴向 / 映射 / 反转）· 麦克风 · 主机屏幕键盘",
    "离开 App 保持串流 · 摇杆死区",
    "交互体验：默认 / 轻享",
  ]),
  ("专业版 Pro", "非消耗型买断 · <b>App 内显示价格</b> · 含 1 天免费体验", True, [
    "超级画质引擎全部能力：HDR / MetalFX 超分 / 插帧 / 自适应帧生成 / 性能自适应",
    "分辨率再加 1080p60 HQ · 快捷菜单全屏比例",
    "触感与扳机：手柄震动 · 手机震动 · 自适应扳机 · 扳机马达模拟 · 手柄喇叭",
    "实体手柄同步灯条 · 低延迟模式 · 虚拟环绕声 · 自动画中画",
    "iCloud 同步 · 输入设备映射（键盘 + 手柄）",
    "实验性专区：增强平滑 / 音频抖动缓冲 / 帧重复 / 共享纹理 / 共享命令缓冲",
    "画面档位：低 / 中 / 高 / 超高 / <b>极致</b> · 交互体验：默认 / 轻享 / 沉浸 / <b>极致</b>",
  ]),
 ],
 "note": "已购青春版可购买「升级包」补差价升到专业版 · 降到青春版时你的画质与手感设置会保留，只关闭专业版专属功能；其余变动按对应默认值套用，App 内会弹窗提醒",
 "sec2k": "PRESETS", "sec2h": "两套预设：画面档位 · 交互体验",
 "sec2p": "会员等级决定你能选到哪几档。选不到的选项会置灰，并挂上 Pro / Pro-Lite 标签。",
 "vt": "画面档位", "vt_sub": "分辨率、码率、画面增强、超分、HDR、插帧、目标帧率与画质调节。",
 "et": "交互体验", "et_sub": "涵盖三个方面：音频（环绕声、低延迟）、手感（虚拟控制器大小与摇杆）、交互（按键布局与画面处理）。",
 "et_help": "交互体验包含三个方面：音频（环绕声、低延迟）、手感（虚拟控制器大小与摇杆）、交互（按键布局与画面处理）。",
 "extreme_hint": "「极致」会开到最高规格，功耗非常高，建议在平板或 Mac 上使用。",
 "default_note": "会员等级变化时的默认值：免费版 → 画面「中」+ 交互「默认」；青春版 → 画面「高」+ 交互「轻享」；专业版 → 画面「超高」+ 交互「沉浸」（可手动切到「极致」，但功耗很高）。",
 "sec3k": "FULL TABLE", "sec3h": "逐项功能对照",
 "sec3p": "每一项功能属于哪一档，以及各档位的默认值。",
 "sec4k": "VALUES", "sec4h": "各档位的实际值",
 "sec4p": "每一档分别是什么值 —— 和 App 里的预设定义完全一致。",
 "sec4hint": "值必须与该档位对应的会员等级相符：用不到的档位只能是「关」或「不改动」，不会出现 Lite 档却开着专业版功能。",
 "colitem": "功能", "colfree": "免费版", "collite": "青春版", "colpro": "专业版", "coldef": "默认值",
 "groups": [
  ("画质 / 视频", [
   ("分辨率档位", "✔ 720p30 / 1080p30", "✔ +720p60 / 1080p60", "✔ +1080p60 HQ", "免费 720p30 · 付费 1080p60"),
   ("视频码率（≥10M）", "—", "✔", "✔", "免费 8M · 付费跟随档位"),
   ("画面增强", "—", "✔", "✔", "关"),
   ("锐利像素", "—", "✔", "✔", "关"),
   ("画质风格（标准 / 鲜艳 / 电影 / 自定义）", "—", "✔", "✔", "标准"),
   ("超分辨率（MetalFX）", "—", "—", "✔", "关"),
   ("HDR", "—", "—", "✔", "关"),
   ("插帧（帧生成）", "—", "—", "✔", "关"),
   ("插帧方式", "—", "—", "✔", "预测式"),
   ("目标帧率", "—", "—", "✔", "60 fps（上限=屏幕刷新率）"),
   ("自适应帧生成（插帧跟着性能自动升降）", "—", "—", "✔", "目标 60 fps"),
   ("性能自适应", "—", "—", "✔", "开"),
   ("全屏比例", "—", "—", "✔", "16:9"),
   ("锐化 / 半径 / 饱和度 / 对比度 / 亮度", "—", "✔", "✔", "锐化 0.25 · 半径 1.8 · 其余 1.0 / 0.0"),
   ("编码", "✔", "✔", "✔", "H.265"),
  ]),
  ("音频", [
   ("虚拟环绕声（空间音频）", "—", "—", "✔", "关"),
   ("声场宽度 / 前后距离 / 混响量", "—", "—", "✔", "1.0 / 0.6 / 0.06"),
   ("低延迟模式", "—", "—", "✔", "关"),
   ("手柄喇叭音效（游戏音效走手柄喇叭）", "—", "—", "✔", "关"),
  ]),
  ("体感与方向（青春版+）", [
   ("体感（陀螺仪）总开关", "—", "✔", "✔", "关"),
   ("体感轴向 / 体感来源", "—", "✔", "✔", "轴向=自动 · 来源=自动"),
   ("体感映射与灵敏度 / 反转体感", "—", "✔", "✔", "反转关"),
   ("陀螺仪校准 / 陀螺仪死区", "—", "✔", "✔", "死区 0.05"),
  ]),
  ("触感与扳机（专业版）", [
   ("手柄震动 / 触感反馈", "—", "—", "✔", "关"),
   ("震动强度（0.5 – 3.0 倍）", "—", "—", "✔", "1.0（原样）"),
   ("手机震动（无外接手柄时）", "—", "—", "✔", "关"),
   ("自适应扳机（扳机效果）", "—", "—", "✔", "关"),
   ("扳机马达模拟 + 强度（0.2 – 2.0）", "—", "—", "✔", "关 · 强度 1.0"),
   ("实体手柄同步灯条", "—", "—", "✔", "关"),
  ]),
  ("输入 / 虚拟控制器", [
   ("虚拟控制器（大小 / 疏密 / 透明度 / 紧凑键 / 摇杆模式）", "—", "✔", "✔", "1.0 / 1.0 / 0.6 · 摇杆固定"),
   ("触摸模式（自动 / 全按键 / 仅触控 / 仅摇杆）", "—", "✔", "✔", "自动"),
   ("触摸布局（按键排布自定义）", "—", "✔", "✔", "默认布局"),
   ("按键互换（○/× 与 △/□）", "—", "✔", "✔", "关"),
   ("虚拟手柄灯条（屏幕上的虚拟手柄）", "—", "✔", "✔", "关"),
   ("摇杆死区", "—", "✔", "✔", "0.05"),
   ("输入设备映射（键盘 + 手柄）", "—", "—", "✔", "—"),
   ("麦克风", "—", "✔", "✔", "关"),
   ("主机屏幕键盘", "—", "✔", "✔", "关"),
  ]),
  ("连接 / 账号", [
   ("LAN 本地串流", "✔", "✔", "✔", "始终可用"),
   ("远程（PSN / 外网地址 / Tailscale）+ 云唤醒", "—", "✔", "✔", "—"),
   ("iCloud 同步（专业版专属）", "—", "—", "✔", "总开关关 · 启动自动同步开"),
   ("免 PIN / PSN 可选自动配对（Apple TV 不需要 PSN 登录）", "✔", "✔", "✔", "始终可用"),
  ]),
  ("其它体验", [
   ("离开 App 保持串流", "—", "✔", "✔", "关"),
   ("画中画", "—", "—", "✔", "开"),
  ]),
  ("实验性专区（专业版专属）", [
   ("增强平滑（关 / 弱 / 强）", "—", "—", "✔", "关"),
   ("音频抖动缓冲", "—", "—", "✔", "关"),
   ("帧重复", "—", "—", "✔", "关"),
   ("共享纹理 / 共享命令缓冲", "—", "—", "✔", "关"),
  ]),
 ],
 "foot": "第三方客户端，与 Sony Interactive Entertainment 无隶属关系",
},
"en": {
 "file": "tiers.html", "dir": "en/",
 "title": "PX Remote — Features & Tiers",
 "desc": "The complete difference between Free, Lite and Pro: quality presets, interaction presets and every default value.",
 "nav": [("Features & tiers", "tiers.html"), ("Pricing", "../index.html#pricing"),
         ("Guides", "../index.html#guide"), ("FAQ", "../index.html#faq"), ("Privacy", "../privacy.html")],
 "kicker": "PLANS & PRESETS", "h1": "Features & tiers",
 "lead": "Three one-time purchases, every feature listed. Below are the two preset systems — Video quality and Interaction — plus the default value of every single item.",
 "sec1k": "TIERS", "sec1h": "Three plans, item by item",
 "sec1p": "No subscription. All three are one-time purchases you keep forever; the free tier streams fully on your local network (30 fps / 8 Mbps) — remote play needs an upgrade.",
 "tiers": [
  ("Free", "¥0 · free forever", False, [
    "720p / 1080p · 30 fps streaming (Video quality: Low / Medium)",
    "Virtual controller (all buttons + touchpad)",
    "Screenshot / recording · freeze frame",
    "PSN optional on iPhone/iPad/Mac (pair with or without PSN; Apple TV needs no PSN sign-in) · auto discovery · one-tap pairing",
    "Interaction: Default",
  ]),
  ("Lite", "One-time purchase · <b>price shown in-app</b>", False, [
    "1080p · 60 fps + high bitrate (Video quality: High)",
    "Picture enhancement · sharp pixels · picture style (vivid / cinema)",
    "Remote play: port forwarding / PSN internet / cloud wake",
    "Custom virtual controller layout · compact buttons · floating sticks",
    "Motion & orientation (switch / axes / mapping / invert) · microphone · console on-screen keyboard",
    "Keep streaming when leaving the app · stick deadzone",
    "Interaction: Default / Light",
  ]),
  ("Pro", "One-time purchase · <b>price shown in-app</b> · 1-day free trial", True, [
    "Everything in the super-quality engine: HDR / MetalFX upscale / frame generation / adaptive frame generation / adaptive performance",
    "Adds the 1080p60 HQ resolution · full-screen aspect in the quick menu",
    "Haptics & triggers: controller rumble · phone haptics · adaptive triggers · trigger motor fallback · controller speaker",
    "Controller lightbar sync · low-latency mode · virtual surround · automatic picture-in-picture",
    "iCloud sync · input device mapping (keyboard + controller)",
    "Experimental area: enhanced smoothing / audio jitter buffer / frame repeat / shared texture / shared command buffer",
    "Video quality: Low / Medium / High / Ultra / <b>Extreme</b> · Interaction: Default / Light / Immersive / <b>Extreme</b>",
  ]),
 ],
 "note": "Lite owners can buy the upgrade pack to top up to Pro · When you drop to Lite your picture and feel settings are kept and only the Pro-only features switch off; other changes fall back to that tier's defaults, and the app tells you",
 "sec2k": "PRESETS", "sec2h": "Two preset systems: Video quality · Interaction",
 "sec2p": "Your membership decides which levels you can pick. Levels above it are greyed out and tagged Pro / Pro-Lite.",
 "vt": "Video quality", "vt_sub": "Resolution, bitrate, picture enhancement, upscale, HDR, frame generation, target frame rate and the picture adjustments.",
 "et": "Interaction", "et_sub": "Three areas: audio (surround, low latency), feel (virtual controller size and sticks), controls (button layout and picture handling).",
 "et_help": "Interaction covers three areas: audio (surround, low latency), feel (virtual controller size and sticks), controls (button layout and picture handling).",
 "extreme_hint": "\"Extreme\" turns everything to the maximum — it draws a lot of power, so a tablet or Mac is recommended.",
 "default_note": "Defaults when your membership changes: Free → Video \"Medium\" + Interaction \"Default\"; Lite → Video \"High\" + Interaction \"Light\"; Pro → Video \"Ultra\" + Interaction \"Immersive\" (you can switch to \"Extreme\" manually, but it draws a lot of power).",
 "sec3k": "FULL TABLE", "sec3h": "Every feature, side by side",
 "sec3p": "Which plan each feature belongs to, and its default value.",
 "sec4k": "VALUES", "sec4h": "What each level actually sets",
 "sec4p": "The value every level applies — exactly the presets the app uses.",
 "sec4hint": "Every value matches the membership of that level: a level whose members cannot use a feature can only switch it off or leave it untouched.",
 "colitem": "Feature", "colfree": "Free", "collite": "Lite", "colpro": "Pro", "coldef": "Default",
 "groups": [
  ("Video", [
   ("Resolution presets", "✔ 720p30 / 1080p30", "✔ +720p60 / 1080p60", "✔ +1080p60 HQ", "Free 720p30 · paid 1080p60"),
   ("High bitrate (≥10M)", "—", "✔", "✔", "Free 8M · paid follows preset"),
   ("Picture enhancement", "—", "✔", "✔", "Off"),
   ("Sharp pixels", "—", "✔", "✔", "Off"),
   ("Picture style (standard / vivid / cinema / custom)", "—", "✔", "✔", "Standard"),
   ("Upscale (MetalFX)", "—", "—", "✔", "Off"),
   ("HDR", "—", "—", "✔", "Off"),
   ("Frame generation", "—", "—", "✔", "Off"),
   ("Blending mode", "—", "—", "✔", "Predictive"),
   ("Target frame rate", "—", "—", "✔", "60 fps (capped by screen refresh)"),
   ("Adaptive frame generation (follows performance)", "—", "—", "✔", "Target 60 fps"),
   ("Adaptive performance", "—", "—", "✔", "On"),
   ("Full-screen aspect", "—", "—", "✔", "16:9"),
   ("Sharpen / radius / saturation / contrast / brightness", "—", "✔", "✔", "Sharpen 0.25 · radius 1.8 · rest 1.0 / 0.0"),
   ("Codec", "✔", "✔", "✔", "H.265"),
  ]),
  ("Audio", [
   ("Virtual surround (spatial audio)", "—", "—", "✔", "Off"),
   ("Sound stage width / depth / reverb", "—", "—", "✔", "1.0 / 0.6 / 0.06"),
   ("Low-latency mode", "—", "—", "✔", "Off"),
   ("Controller speaker (game audio through the pad)", "—", "—", "✔", "Off"),
  ]),
  ("Motion & orientation (Lite+)", [
   ("Motion (gyroscope) master switch", "—", "✔", "✔", "Off"),
   ("Motion axes / motion source", "—", "✔", "✔", "Axes = auto · source = auto"),
   ("Motion mapping & sensitivity / invert motion", "—", "✔", "✔", "Invert off"),
   ("Gyro calibration / gyro deadzone", "—", "✔", "✔", "Deadzone 0.05"),
  ]),
  ("Haptics & triggers (Pro)", [
   ("Controller rumble / haptic feedback", "—", "—", "✔", "Off"),
   ("Rumble strength (0.5 – 3.0×)", "—", "—", "✔", "1.0 (as-is)"),
   ("Phone haptics (no controller connected)", "—", "—", "✔", "Off"),
   ("Adaptive triggers", "—", "—", "✔", "Off"),
   ("Trigger motor fallback + strength (0.2 – 2.0)", "—", "—", "✔", "Off · strength 1.0"),
   ("Controller lightbar sync", "—", "—", "✔", "Off"),
  ]),
  ("Input / virtual controller", [
   ("Virtual controller (size / spread / opacity / compact / stick mode)", "—", "✔", "✔", "1.0 / 1.0 / 0.6 · fixed sticks"),
   ("Touch mode (auto / all buttons / touch only / sticks only)", "—", "✔", "✔", "Auto"),
   ("Touch layout (custom button placement)", "—", "✔", "✔", "Default layout"),
   ("Swap ○/× and △/□", "—", "✔", "✔", "Off"),
   ("Virtual controller lightbar (on screen)", "—", "✔", "✔", "Off"),
   ("Stick deadzone", "—", "✔", "✔", "0.05"),
   ("Input device mapping (keyboard + controller)", "—", "—", "✔", "—"),
   ("Microphone", "—", "✔", "✔", "Off"),
   ("Console on-screen keyboard", "—", "✔", "✔", "Off"),
  ]),
  ("Connection / account", [
   ("LAN streaming", "✔", "✔", "✔", "Always available"),
   ("Remote play (PSN / port forwarding / Tailscale) + cloud wake", "—", "✔", "✔", "—"),
   ("iCloud sync", "—", "✔", "✔", "Master off · sync on launch on"),
   ("No-PIN / PSN-optional auto pairing (Apple TV needs no PSN sign-in)", "✔", "✔", "✔", "Always available"),
  ]),
  ("Other", [
   ("Keep streaming when leaving the app", "—", "✔", "✔", "Off"),
   ("Picture-in-picture", "—", "—", "✔", "On"),
  ]),
  ("Experimental area (Pro only)", [
   ("Enhanced smoothing (off / weak / strong)", "—", "—", "✔", "Off"),
   ("Audio jitter buffer", "—", "—", "✔", "Off"),
   ("Frame repeat", "—", "—", "✔", "Off"),
   ("Shared texture / shared command buffer", "—", "—", "✔", "Off"),
  ]),
 ],
 "foot": "Third-party client, not affiliated with Sony Interactive Entertainment",
},
"ja": {
 "file": "tiers.html", "dir": "ja/",
 "title": "PX Remote — 機能とプラン比較",
 "desc": "無料版 / Lite / Pro の機能の違い：画質プリセット、操作体験、各項目の既定値を一覧で公開。",
 "nav": [("機能とプラン", "tiers.html"), ("価格", "../index.html#pricing"),
         ("ガイド", "../index.html#guide"), ("FAQ", "../index.html#faq"), ("プライバシー", "../privacy.html")],
 "kicker": "PLANS & PRESETS", "h1": "機能とプラン比較",
 "lead": "3つの買い切りプラン。機能から既定値まで具体的に公開しています。下に「画質プリセット」と「操作体験」の2つのプリセットと、各項目の既定値を記載しています。",
 "sec1k": "TIERS", "sec1h": "3つのプランを項目ごとに",
 "sec1p": "サブスクriptなし。いずれも買い切り・永久利用で、無料版でも LAN ではしっかりストリーミングできます（30fps / 8Mbps）。遠隔プレイにはアップグレードが必要です。",
 "tiers": [
  ("無料版", "¥0 · 永久無料", False, [
    "720p / 1080p · 30fps ストリーミング（画質：低 / 中）",
    "バーチャルコントローラ（全ボタン + タッチパッド）",
    "スクリーンショット / 録画 · フレーム固定",
    "PSNは任意（iPhone/iPad/Mac はログイン有無どちらでも可。Apple TV は PSN ログイン不要）· 自動検出 · ワンタップペアリング",
    "操作体験：標準",
  ]),
  ("Lite", "買い切り · <b>価格はアプリ内に表示</b>", False, [
    "1080p · 60fps + 高ビットレート（画質：高）",
    "画質強化 · シャープピクセル · 画質スタイル（鮮やか / シネマ）",
    "遠隔プレイ：ポート転送 / PSN インターネット / クラウド復帰",
    "バーチャルコントローラの配置変更 · コンパクトボタン · フローティングスティック",
    "モーションと方向（スイッチ / 軸 / マッピング / 反転）· マイク · 本体のオンスクリーンキーボード",
    "アプリを閉じても配信を継続 · スティックデッドゾーン",
    "操作体験：標準 / 轻度",
  ]),
  ("Pro", "買い切り · <b>価格はアプリ内に表示</b> · 1日間無料体験", True, [
    "スーパー画質エンジンの全機能：HDR / MetalFX アップスケール / フレーム生成 / 適応フレーム生成 / 性能自動調整",
    "解像度 1080p60 HQ 追加 · クイックメニューの全画面アスペクト",
    "触覚とトリガー：コントローラ振動 · 端末触覚 · アダプティブトリガー · トリガーモータ代用 · スピーカー",
    "コントローラライトバー同期 · 低遅延モード · バーチャルサラウンド · 自動 PiP",
    "iCloud 同期 · 入力デバイス割り当て（キーボード + コントローラ）",
    "実験機能：強化スムージング / 音声ジッタバッファ / フレームリピート / 共有テクスチャ / 共有コマンドバッファ",
    "画質：低 / 中 / 高 / 超高 / <b>極限</b> · 操作体験：標準 / 轻度 / 没入 / <b>極限</b>",
  ]),
 ],
 "note": "Lite 購入者はアップグレードパックで Pro へ差額決済できます · Lite へ下がった場合、画質と操作感の設定はそのまま残り、Pro 専用機能だけがOFFになります（その他の変更は各プランの既定値を適用し、アプリが通知します）",
 "sec2k": "PRESETS", "sec2h": "2つのプリセット：画質 · 操作体験",
 "sec2p": "選べる段階は会員プランで決まります。上限を超える項目はグレー表示になり、Pro / Pro-Lite タグが付きます。",
 "vt": "画質プリセット", "vt_sub": "解像度、ビットレート、画質強化、アップスケール、HDR、フレーム生成、目標フレームレートと画質調整。",
 "et": "操作体験", "et_sub": "3つの要素：音（サラウンド・低遅延）、操作性（バーチャルコントローラーの大きさとスティック）、操作（ボタン配置と映像処理）。",
 "et_help": "操作体験には3つの要素が含まれます：音（サラウンド・低遅延）、操作性（バーチャルコントローラーの大きさとスティック）、操作（ボタン配置と映像処理）。",
 "extreme_hint": "「極限」はすべてを最高設定にします。消費電力がかなり高いため、タブレットや Mac でのご利用をおすすめします。",
 "default_note": "会員プランが変わったときの既定値：無料版 → 画質「中」+ 操作体験「標準」；Lite → 画質「高」+ 操作体験「轻度」；Pro → 画質「超高」+ 操作体験「没入」（「極限」は手動で切り替え可能ですが、消費電力がかなり高い）。",
 "sec3k": "FULL TABLE", "sec3h": "機能ごとの一覧",
 "sec3p": "各機能がどのプランに属するかと、その既定値。",
 "sec4k": "VALUES", "sec4h": "各段階の実際の値",
 "sec4p": "各段階が設定する値（アプリと同じプリセット定義）。",
 "sec4hint": "値は各段階の会員プランと整合しています：その段階の会員が使えない機能は「オフ」か「変更なし」しか指定できません。",
 "colitem": "機能", "colfree": "無料版", "collite": "Lite", "colpro": "Pro", "coldef": "既定値",
 "groups": [
  ("画質 / 映像", [
   ("解像度プリセット", "✔ 720p30 / 1080p30", "✔ +720p60 / 1080p60", "✔ +1080p60 HQ", "無料 720p30 · 有料 1080p60"),
   ("高ビットレート（≥10M）", "—", "✔", "✔", "無料 8M · 有料はプリセット追従"),
   ("画質強化", "—", "✔", "✔", "オフ"),
   ("シャープピクセル", "—", "✔", "✔", "オフ"),
   ("画質スタイル（標準 / 鮮やか / シネマ / カスタム）", "—", "✔", "✔", "標準"),
   ("アップスケール（MetalFX）", "—", "—", "✔", "オフ"),
   ("HDR", "—", "—", "✔", "オフ"),
   ("フレーム生成", "—", "—", "✔", "オフ"),
   ("補間方式", "—", "—", "✔", "予測"),
   ("目標フレームレート", "—", "—", "✔", "60fps（画面のリフレッシュレートが上限）"),
   ("適応フレーム生成（性能に合わせて自動調整）", "—", "—", "✔", "目標 60fps"),
   ("性能自動調整", "—", "—", "✔", "オン"),
   ("全画面アスペクト", "—", "—", "✔", "16:9"),
   ("シャープ / 半径 / 彩度 / コントラスト / 明るさ", "—", "✔", "✔", "シャープ 0.25 · 半径 1.8 · 他 1.0 / 0.0"),
   ("エンコード", "✔", "✔", "✔", "H.265"),
  ]),
  ("音", [
   ("バーチャルサラウンド（空間音声）", "—", "—", "✔", "オフ"),
   ("音場幅 / 前後距離 / リバーブ", "—", "—", "✔", "1.0 / 0.6 / 0.06"),
   ("低遅延モード", "—", "—", "✔", "オフ"),
   ("コントローラスピーカー（ゲーム音をスピーカーで）", "—", "—", "✔", "オフ"),
  ]),
  ("モーションと方向（Lite+）", [
   ("モーション（ジャイロ）総合スイッチ", "—", "✔", "✔", "オフ"),
   ("モーション軸 / モーションソース", "—", "✔", "✔", "軸=自動 · ソース=自動"),
   ("モーションのマッピングと感度 / 反転", "—", "✔", "✔", "反転オフ"),
   ("ジャイロ較正 / ジャイロデッドゾーン", "—", "✔", "✔", "デッドゾーン 0.05"),
  ]),
  ("触覚とトリガー（Pro）", [
   ("コントローラ振動 / 触覚フィードバック", "—", "—", "✔", "オフ"),
   ("振動の強さ（0.5 – 3.0 倍）", "—", "—", "✔", "1.0（そのまま）"),
   ("端末触覚（コントローラ未接続時）", "—", "—", "✔", "オフ"),
   ("アダプティブトリガー", "—", "—", "✔", "オフ"),
   ("トリガーモータ代用 + 強度（0.2 – 2.0）", "—", "—", "✔", "オフ · 強度 1.0"),
   ("コントローラライトバー同期", "—", "—", "✔", "オフ"),
  ]),
  ("入力 / バーチャルコントローラ", [
   ("バーチャルコントローラ（大きさ / 疎密 / 透過率 / コンパクト / スティックモード）", "—", "✔", "✔", "1.0 / 1.0 / 0.6 · スティック固定"),
   ("タッチモード（自動 / 全ボタン / タッチのみ / スティックのみ）", "—", "✔", "✔", "自動"),
   ("タッチレイアウト（ボタン配置のカスタマイズ）", "—", "✔", "✔", "標準レイアウト"),
   ("○/× と △/□ の入れ替え", "—", "✔", "✔", "オフ"),
   ("バーチャルコントローラのライトバー（画面上）", "—", "✔", "✔", "オフ"),
   ("スティックデッドゾーン", "—", "✔", "✔", "0.05"),
   ("入力デバイス割り当て（キーボード + コントローラ）", "—", "—", "✔", "—"),
   ("マイク", "—", "✔", "✔", "オフ"),
   ("本体のオンスクリーンキーボード", "—", "✔", "✔", "オフ"),
  ]),
  ("接続 / アカウント", [
   ("LAN ストリーミング", "✔", "✔", "✔", "常に利用可能"),
   ("遠隔プレイ（PSN / ポート転送 / Tailscale）+ クラウド復帰", "—", "✔", "✔", "—"),
   ("iCloud 同期（Pro 専用）", "—", "—", "✔", "マスターオフ · 起動時自動同期オン"),
   ("PIN 不要 / PSN任意の自動ペアリング（Apple TV は PSN ログイン不要）", "✔", "✔", "✔", "常に利用可能"),
  ]),
  ("その他", [
   ("アプリを閉じても配信を継続", "—", "✔", "✔", "オフ"),
   ("ピクチャ・イン・ピクチャ", "—", "—", "✔", "オン"),
  ]),
  ("実験機能（Pro 専用）", [
   ("強化スムージング（オフ / 弱 / 強）", "—", "—", "✔", "オフ"),
   ("音声ジッタバッファ", "—", "—", "✔", "オフ"),
   ("フレームリピート", "—", "—", "✔", "オフ"),
   ("共有テクスチャ / 共有コマンドバッファ", "—", "—", "✔", "オフ"),
  ]),
 ],
 "foot": "サードパーティ製クライアント。Sony Interactive Entertainment とは関係ありません",
},
}

def build(tag):
    d = L[tag]
    nav = "".join('<a href="%s">%s</a>' % (href, name) for name, href in d["nav"])
    tier_cards = []
    for name, price, pro, items in d["tiers"]:
        lis = "".join("<li>%s</li>" % x for x in items)
        tier_cards.append(
            '<div class="tier reveal%s">%s<h3>%s</h3><div class="price">%s</div><ul>%s</ul></div>'
            % (" pro" if pro else "", '<span class="tag">完整体验</span>' if pro and tag == "zh" else
               ('<span class="tag">Full experience</span>' if pro and tag == "en" else
                ('<span class="tag">フル体験</span>' if pro else "")), name, price, lis))
    groups = []
    for gname, rows in d["groups"]:
        trs = []
        for item, f, l, p, df in rows:
            trs.append("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td class=\"dim\">%s</td></tr>"
                       % (item, f, l, p, df))
        groups.append('<h3 class="grp">%s</h3><table class="ft"><thead><tr><th>%s</th><th>%s</th><th>%s</th><th>%s</th><th>%s</th></tr></thead><tbody>%s</tbody></table>'
                      % (gname, d["colitem"], d["colfree"], d["collite"], d["colpro"], d["coldef"], "".join(trs)))
    css = style + """
    table.ft{width:100%;border-collapse:collapse;margin:0 0 26px;font-size:14px}
    table.ft th,table.ft td{padding:10px 12px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
    table.ft th{color:var(--sub);font-weight:600;font-size:12.5px;text-transform:uppercase;letter-spacing:.04em}
    table.ft td.dim{color:var(--sub)}
    h3.grp{font-size:16px;margin:26px 0 10px;color:var(--accent2)}
    .presetbox{background:var(--panel);border:1px solid var(--line);border-radius:var(--r);padding:18px 20px;margin-bottom:14px}
    .presetbox h3{margin:0 0 4px;font-size:17px}
    .presetbox .sub{color:var(--sub);font-size:13.5px;margin:0 0 10px}
    .levels{display:flex;gap:8px;flex-wrap:wrap;margin-top:4px}
    .lv{border:1px solid var(--line);border-radius:9px;padding:7px 13px;font-size:13.5px;color:var(--sub);background:var(--bg2)}
    .lv.on{border-color:var(--accent);color:var(--ink);background:rgba(46,143,255,.12)}
    .lv b{display:block;font-size:11px;color:var(--accent2);font-weight:600;letter-spacing:.03em}
    .hintbox{margin-top:10px;padding:10px 12px;border-radius:10px;background:rgba(46,143,255,.08);
             border:1px solid rgba(46,143,255,.25);color:var(--ink);font-size:13.5px}
    .tier .more{color:var(--sub);font-size:13px;margin-top:8px}
    table.ft td.vname{color:var(--ink)}
    table.ft td.vname small{display:block;color:var(--sub);font-size:11px;
      font-family:ui-monospace,SFMono-Regular,Menlo,monospace}
    table.ft td .on{color:var(--good);font-weight:700}
    table.ft td .off{color:#4d566b}
    table.ft td .na{color:#4d566b;font-style:italic;font-size:12.5px}
    table.ft tr.vgrp td{background:rgba(34,211,238,.06);color:var(--accent2);
      font-weight:700;font-size:12.5px;letter-spacing:.04em}
    th .lvtag{display:inline-block;margin-left:7px;font-size:10px;letter-spacing:.05em;
      padding:1px 6px;border-radius:999px;vertical-align:middle}
    th .lvtag.free{background:rgba(152,162,184,.16);color:#c3cbdb}
    th .lvtag.lite{background:rgba(46,143,255,.16);color:#9ccaff}
    th .lvtag.pro{background:rgba(251,191,36,.16);color:#ffd98a}
    """
    langs = ('<a href="../" class="%s">中文</a><a href="../en/" class="%s">EN</a><a href="../ja/" class="%s">日本語</a>'
             % ("on" if tag == "zh" else "", "on" if tag == "en" else "", "on" if tag == "ja" else ""))
    html = f"""<!DOCTYPE html>
<html lang="{ {'zh':'zh-CN','en':'en','ja':'ja'}[tag] }">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{d['title']}</title>
<meta name="description" content="{d['desc']}">
<style>{css}</style>
</head>
<body>
<nav>
  <div class="wrap">
    <a class="brand" href="{d['dir']}index.html" aria-label="PX Remote">
      <svg viewBox="0 0 24 24" fill="none" stroke="#2e8fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <rect x="2.5" y="6.5" width="19" height="11" rx="5.5"/><path d="M8.5 10v4M6.5 12h4"/><circle cx="16" cy="11" r="1.1" fill="#2e8fff" stroke="none"/><circle cx="18.2" cy="13.2" r="1.1" fill="#2e8fff" stroke="none"/>
      </svg>
      PX Remote
    </a>
    <div class="navright">
      <div class="navlinks">{nav}</div>
      <div class="langsw">{langs}</div>
    </div>
  </div>
</nav>
<header class="hero" id="top">
  <div class="hero-bg" aria-hidden="true"></div>
  <div class="wrap">
    <div class="sec-head reveal">
      <div class="kicker">{d['kicker']}</div>
      <h1>{d['h1']}</h1>
      <p>{d['lead']}</p>
    </div>
  </div>
</header>
<section id="tiers">
  <div class="wrap">
    <div class="sec-head reveal"><div class="kicker">{d['sec1k']}</div><h2>{d['sec1h']}</h2><p>{d['sec1p']}</p></div>
    <div class="tiers">{''.join(tier_cards)}</div>
    <p class="tier-note">{d['note']}</p>
  </div>
</section>
<section id="presets" style="background:var(--bg2);border-top:1px solid var(--line);border-bottom:1px solid var(--line)">
  <div class="wrap">
    <div class="sec-head reveal"><div class="kicker">{d['sec2k']}</div><h2>{d['sec2h']}</h2><p>{d['sec2p']}</p></div>
    <div class="presetbox reveal">
      <h3>{d['vt']}</h3>
      <p class="sub">{d['vt_sub']}</p>
      <div class="levels">
        <span class="lv"><b>FREE</b>{'低' if tag=='zh' else ('Low' if tag=='en' else '低')}</span>
        <span class="lv"><b>FREE</b>{'中' if tag=='zh' else ('Medium' if tag=='en' else '中')}</span>
        <span class="lv"><b>LITE</b>{'高' if tag=='zh' else ('High' if tag=='en' else '高')}</span>
        <span class="lv"><b>PRO</b>{'超高' if tag=='zh' else ('Ultra' if tag=='en' else '超高')}</span>
        <span class="lv"><b>PRO</b>{'极致' if tag=='zh' else ('Extreme' if tag=='en' else '極限')}</span>
      </div>
    </div>
    <div class="presetbox reveal">
      <h3>{d['et']}</h3>
      <p class="sub">{d['et_sub']}</p>
      <div class="levels">
        <span class="lv"><b>FREE</b>{'默认' if tag=='zh' else ('Default' if tag=='en' else '標準')}</span>
        <span class="lv"><b>LITE</b>{'轻享' if tag=='zh' else ('Light' if tag=='en' else '轻度')}</span>
        <span class="lv"><b>PRO</b>{'沉浸' if tag=='zh' else ('Immersive' if tag=='en' else '没入')}</span>
        <span class="lv"><b>PRO</b>{'极致' if tag=='zh' else ('Extreme' if tag=='en' else '極限')}</span>
      </div>
      <div class="hintbox">{d['extreme_hint']}</div>
      <div class="hintbox" style="background:rgba(52,211,153,.08);border-color:rgba(52,211,153,.25)">{d['default_note']}</div>
    </div>
  </div>
</section>
<section id="values" style="background:var(--bg2);border-top:1px solid var(--line)">
  <div class="wrap">
    <div class="sec-head reveal"><div class="kicker">{d['sec4k']}</div><h2>{d['sec4h']}</h2><p>{d['sec4p']}</p></div>
    {values_tables(tag, d)}
    <div class="hintbox">{d['sec4hint']}</div>
  </div>
</section>
<section id="full">
  <div class="wrap">
    <div class="sec-head reveal"><div class="kicker">{d['sec3k']}</div><h2>{d['sec3h']}</h2><p>{d['sec3p']}</p></div>
    {''.join(groups)}
  </div>
</section>
<footer class="gfoot">
  <div class="wrap">
    <span>© 2026 len0day · PX Remote</span>
    <span><a href="{d['dir']}privacy.html">{d['foot']}</a></span>
  </div>
</footer>
</body>
</html>
"""
    path = os.path.join(ROOT, d["dir"], d["file"])
    io.open(path, "w", encoding="utf-8").write(html)
    print("wrote", path, len(html))

for tag in ("zh", "en", "ja"):
    build(tag)
