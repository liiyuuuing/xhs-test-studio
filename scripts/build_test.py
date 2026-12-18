#!/usr/bin/env python3
"""Validate a test specification and assemble its offline delivery files."""

import argparse
import base64
import getpass
import hashlib
import html
import json
import re
import sys
import tempfile
from pathlib import Path

if __package__:
    from .product_images import export_images
else:
    from product_images import export_images

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "templates" / "source"
THEMES = ("dark-radar", "cream-editorial", "minimal-score")
DEMO_CODE = "STUDIO-DEMO"
ID = re.compile(r"[a-z][a-z0-9-]{0,39}")
COLOR = re.compile(r"#[0-9a-fA-F]{6}")
CODE = re.compile(r"[A-Z0-9-]{4,24}")
MARKER = re.compile(r"%%([A-Z_]+)%%")
DISCLAIMER = "仅供趣味娱乐与自我探索参考。"


def expect(condition, message):
    if not condition:
        raise ValueError(message)


def object_fields(value, fields, label, optional=""):
    required = set(fields.split())
    allowed = required.union(optional.split())
    expect(isinstance(value, dict) and required <= value.keys() <= allowed,
           f"{label} 的字段应为 {fields}" + (f"，可选 {optional}" if optional else ""))


def string(value, limit, label):
    expect(isinstance(value, str) and 0 < len(value.strip()) <= limit
           and not any(ord(ch) < 32 for ch in value),
           f"{label} 需要一行文字，最多 {limit} 字")


def array(value, minimum, maximum, label):
    expect(isinstance(value, list) and minimum <= len(value) <= maximum,
           f"{label} 需要 {minimum}～{maximum} 项")


def unique_id(value, seen, label):
    expect(isinstance(value, str) and ID.fullmatch(value) and value not in seen,
           f"{label} 需要未使用的小写英文 ID")
    seen.add(value)


def read_config(path):
    config = json.loads(path.read_text(encoding="utf-8"))
    object_fields(config, "id mode theme title subtitle coverHook dimensions questions results",
                  "配置", optional="chart exampleAnswers secondCover")
    unique_id(config["id"], set(), "产品")
    expect(config["mode"] in ("quiz", "photo"), "mode 必须为 quiz 或 photo")
    expect(config["theme"] in THEMES, "theme 应为 " + "、".join(THEMES))
    photo = config["mode"] == "photo"
    if "chart" in config:
        expect(not photo and config["chart"] in ("bars", "radar"), "仅问答可选 chart（bars 或 radar）")
    expect(config.get("secondCover", "gallery") in ("gallery", "example"),
           "secondCover 应为 gallery 或 example")
    string(config["title"], 22, "title")
    string(config["subtitle"], 62, "subtitle")
    string(config["coverHook"], 25, "coverHook")

    array(config["dimensions"], 3, 3 if photo else 7, "dimensions")
    dimensions = set()
    for dimension in config["dimensions"]:
        object_fields(dimension, "id label low high", "维度")
        unique_id(dimension["id"], dimensions, "维度")
        string(dimension["label"], 8, "维度名")
        string(dimension["low"], 8, "低端标签")
        string(dimension["high"], 8, "高端标签")

    array(config["questions"], 6 if photo else 15, 24 if photo else 30, "questions")
    ranges = dict.fromkeys(dimensions, 0)
    prompts = set()
    for question in config["questions"]:
        object_fields(question, "prompt choices", "题目")
        string(question["prompt"], 75, "题干")
        expect(question["prompt"].strip() not in prompts, "题干不能重复")
        prompts.add(question["prompt"].strip())
        choices = question["choices"]
        array(choices, 2 if photo else 3, 2 if photo else 5, "选项")
        labels = set()
        colors = set()
        for choice in choices:
            object_fields(choice, "label scores color" if photo else "label scores", "选项")
            string(choice["label"], 38, "选项文案")
            expect(choice["label"].strip() not in labels, "同题的选项不能重复")
            labels.add(choice["label"].strip())
            scores = choice["scores"]
            expect(isinstance(scores, dict) and scores.keys() <= dimensions
                   and all(type(score) is int and 0 <= score <= 5 for score in scores.values()),
                   "scores 的键必须对应维度，分值须为 0～5 的整数")
            if photo:
                color = choice["color"]
                expect(isinstance(color, str) and COLOR.fullmatch(color)
                       and color.lower() not in colors, "每题色布须为两个不同的 #RRGGBB")
                colors.add(color.lower())
        variations = set()
        for dimension in dimensions:
            scores = [choice["scores"].get(dimension, 0) for choice in choices]
            if min(scores) != max(scores):
                variations.add(dimension)
                ranges[dimension] += 1
        expect(bool(variations), "每题至少影响一个维度")
        if photo:
            expect(len(variations) == 1, "每组色布只比较一个维度")
    expect(all(count >= 2 for count in ranges.values()), "每个维度至少由两题区分")
    if "exampleAnswers" in config:
        answers = config["exampleAnswers"]
        expect(isinstance(answers, str) and len(answers) == len(config["questions"]),
               "exampleAnswers 须为每题一个大写选项字母")
        for i, (letter, question) in enumerate(zip(answers, config["questions"]), 1):
            expect(letter in "ABCDE"[:len(question["choices"])], f"exampleAnswers 第 {i} 题选项无效")

    array(config["results"], 6, 12, "results")
    ids = set()
    profiles = set()
    for result in config["results"]:
        extra = " palette avoid" if photo else ""
        object_fields(result, "id title descriptor summary quote profile tips" + extra, "结果")
        unique_id(result["id"], ids, "结果")
        string(result["title"], 14, "结果名")
        string(result["descriptor"], 23, "结果副标题")
        string(result["summary"], 128, "结果说明")
        string(result["quote"], 30, "分享短句")
        profile = result["profile"]
        expect(isinstance(profile, dict) and profile.keys() == dimensions
               and all(type(score) is int and 0 <= score <= 100 for score in profile.values()),
               "结果 profile 须包含全部维度，每项取 0～100 整数")
        signature = tuple(sorted(profile.items()))
        expect(signature not in profiles, "不同结果需要不同的计分画像")
        profiles.add(signature)
        array(result["tips"], 2, 4, "结果建议")
        for tip in result["tips"]:
            object_fields(tip, "title text", "建议")
            string(tip["title"], 12, "建议标题")
            string(tip["text"], 65, "建议正文")
        if photo:
            for key in ("palette", "avoid"):
                array(result[key], 3, 6, key)
                expect(all(isinstance(color, str) and COLOR.fullmatch(color) for color in result[key]),
                       f"{key} 每项须为 #RRGGBB")
    return config


def render(template, values):
    content = (SOURCE / template).read_text(encoding="utf-8")
    return MARKER.sub(lambda match: values[match[1]], content)


def inline_json(data):
    # A supplied title must not be able to close the script element.
    content = json.dumps(data, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    for character in ("<", ">", "&", "\u2028", "\u2029"):
        content = content.replace(character, f"\\u{ord(character):04x}")
    return content


def artwork_uri(path):
    if path is None:
        return ""
    expect(path.stat().st_size <= 2 * 1024 * 1024, "主视觉请压缩到 2 MB 以内")
    data = path.read_bytes()
    if data.startswith(b"\xff\xd8\xff"):
        mime = "image/jpeg"
    elif data.startswith(b"\x89PNG\r\n\x1a\n"):
        mime = "image/png"
    elif data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        mime = "image/webp"
    else:
        raise ValueError("主视觉须为 JPEG、PNG 或 WebP")
    return f"data:{mime};base64," + base64.b64encode(data).decode("ascii")


def quiz_page(config, code, preview, artwork=""):
    revision = hashlib.sha256(inline_json([config, code]).encode()).hexdigest()[:16]
    data = {**config, "accessCode": code, "revision": revision, "preview": preview}
    return render("quiz.html", {
        "TITLE": html.escape(config["title"]),
        "THEME": config["theme"],
        "DISCLAIMER": DISCLAIMER,
        "STYLE": (SOURCE / "quiz.css").read_text(encoding="utf-8"),
        "SCRIPT": "\n".join((SOURCE / name).read_text(encoding="utf-8") for name in ("report.js", "quiz.js")),
        "DATA": inline_json(data),
        "ARTWORK": f'<img id="cover-artwork" alt="" src="{artwork}" hidden>' if artwork else "",
    })


def cover_layout(config, artwork=""):
    photo = config["mode"] == "photo"
    results = config["results"]
    hook = config["coverHook"]
    front, comma, back = hook.partition("，")
    if comma and 2 <= len(front) <= 8 and 2 <= len(back) <= 9:
        hook_markup = f'<span>{html.escape(front + comma)}</span><span>{html.escape(back)}</span>'
    else:
        hook_markup = html.escape(hook)
    chips = "\n".join(f'<li>{html.escape(item["title"])}</li>' for item in results[:5])
    return render("covers.html", {
        "STYLE": (SOURCE / "quiz.css").read_text(encoding="utf-8"),
        "TITLE": html.escape(config["title"]),
        "THEME": config["theme"],
        "HOOK": hook_markup,
        "COUNT": str(len(config["questions"])),
        "RESULT_COUNT": str(len(results)),
        "UNIT": "组色布对比" if photo else "道原创题",
        "CHIPS": chips,
        "SECOND": config.get("secondCover", "gallery"),
        "REPORT": (SOURCE / "report.js").read_text(encoding="utf-8"),
        "DATA": inline_json(config),
        "GUIDE_LABEL": "上脸配色建议" if photo else "行动建议",
        "SHARE_LABEL": "可保存的个人色卡" if photo else "可保存的结果海报",
        "OPEN": "订单链接 → 输入通用码 → 选图试色" if photo else "订单链接 → 输入通用码 → 开始答题",
        "DISCLAIMER": DISCLAIMER,
        "ARTWORK": f'<img class="cover-art" alt="" src="{artwork}">' if artwork else "",
    })


def fulfillment(config, code):
    photo = config["mode"] == "photo"
    activity = "在本机选择一张照片并完成色布对比" if photo else "逐题选择，可返回修改"
    count = f'{len(config["questions"])} 组色布对比' if photo else f'{len(config["questions"])} 道题'
    extra = "照片仅用于当前页面的对比，结果海报仅包含生成的色卡与文字。\n" if photo else ""
    return f"""# {config['title']} · 自动发货与详情页话术

## 订单自动发货

自动发货链接填写【替换为你的正式 HTTPS 测试网址】。内容说明可复制以下文案。

> 打开订单里的测试链接，输入通用码 {code}。{activity}，完成后可预览并保存结果海报。支持重新测试。请保留订单交付信息，本测试仅供趣味娱乐与自我探索参考。

## 商品详情

{config['subtitle']}

交付为在线测试页面、结果报告及可保存的 PNG 海报。共有 {count}，可匹配 {len(config['results'])} 种结果。
{extra}
- 建议使用手机浏览器打开。若内置浏览器不支持下载，先尝试长按结果图保存，或复制网址到系统浏览器。
- 请在详情页准确说明兼容环境、是否可重测和售后方式，遵循实际类目及平台规则。
- 本商品使用共享通用码。浏览器记住本机解锁和结果，收到相同网址及通用码的人可以使用。

## 卖家发布前核对

1. 静态托管只上传买家要打开的 index.html。本文件和原始配置用于卖家交付准备。
2. 用手机移动网络打开已绑定的正式 HTTPS 域名并实测。EdgeOne 的签名预览链接可能仅有 3 小时有效期，发货填写稳定的自定义域名，检查 HTTPS 和证书。
3. 核对该商品在千帆提供的自动发货字段及类目权限。配置固定链接和说明，实测一笔授权订单后再正式使用。交易留在站内。
4. 公开仓库只用演示码，正式文件和真实码在卖家的本地交付目录管理。纯前端口令仅提供轻量入口控制。

[EdgeOne 域名管理](https://pages.edgeone.ai/zh/document/domain-overview) · [小红书电子资源类目规范](https://school.xiaohongshu.com/rule/detail/26/119683)
"""


def build(config, output, code, preview, artwork="", *, images_only=False):
    expect(not output.exists() and not output.is_symlink(), f"目标已存在，请换一个目录: {output}")
    images = export_images(cover_layout(config, artwork))
    files = dict(images)
    if not images_only:
        files["index.html"] = quiz_page(config, code, preview, artwork).encode("utf-8")
        files["自动发货与详情页话术.md"] = fulfillment(config, code).encode("utf-8")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as staging:
        staging = Path(staging)
        for filename, content in files.items():
            (staging / filename).write_bytes(content)
        output.mkdir()
        published = []
        try:
            for filename in files:
                destination = output / filename
                with destination.open("xb") as stream:
                    published.append(destination)
                    stream.write((staging / filename).read_bytes())
        except OSError:
            for destination in published:
                destination.unlink(missing_ok=True)
            try:
                output.rmdir()
            except OSError:
                pass
            raise
    return images


def previews(config, artwork=""):
    for theme in THEMES:
        themed = {**config, "theme": theme}
        path = ROOT / "templates" / f"theme-{theme}.html"
        path.write_text(quiz_page(themed, DEMO_CODE, True, artwork), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, help_text in (
        ("check", "只校验题库 JSON"),
        ("build", "生成网站、三张 1080×1440 PNG 主图和发货文案"),
        ("images", "只生成三张 1080×1440 PNG 主图"),
        ("previews", "维护者用，通过演示题库重新生成公开模板"),
    ):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("--config", type=Path, required=True)
        if name != "check":
            command.add_argument("--artwork", type=Path, help="嵌入有权使用的本地主视觉（JPEG、PNG 或 WebP）")
        if name in ("build", "images"):
            command.add_argument("--output", type=Path, required=True)
        if name == "build":
            command.add_argument("--demo", action="store_true", help="使用公开演示码 STUDIO-DEMO")
            command.add_argument("--preview", action="store_true", help="开启演示结果预览")
    args = parser.parse_args()
    try:
        config = read_config(args.config)
        artwork = artwork_uri(getattr(args, "artwork", None))
        if args.command == "build":
            expect(not args.preview or args.demo, "结果预览仅可在 --demo 模式开启")
            if args.demo:
                code = DEMO_CODE
            else:
                expect(sys.stdin.isatty(), "正式口令需在交互式终端输入。自测可用 --demo")
                code = getpass.getpass("输入本商品通用码（4～24 位英文字母、数字或横线）: ").strip().upper()
                expect(CODE.fullmatch(code) and code != DEMO_CODE, "请使用符合格式的正式通用码")
            images = build(config, args.output, code, args.preview, artwork)
        elif args.command == "images":
            images = build(config, args.output, None, False, artwork, images_only=True)
        elif args.command == "previews":
            previews(config, artwork)
            print("已更新 3 套网页主题预览")
        else:
            print(f"配置通过：{config['title']} / {len(config['questions'])} 题 / {len(config['results'])} 种结果")
        if args.command in ("build", "images"):
            print(f"已生成 {args.output}")
            for name, data in images.items():
                print(f"{args.output / name}  1080×1440  {len(data):,} 字节")
        return 0
    except (OSError, ValueError, EOFError) as error:
        print(f"生成失败：{error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
