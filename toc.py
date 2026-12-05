"""markdown-toc: делает оглавление для Markdown-файла по заголовкам.

Примеры:
    python toc.py README.md              # выводит оглавление
    python toc.py README.md --insert     # вставляет между метками <!-- toc --> и <!-- /toc -->
"""
import argparse
import re
import sys
from pathlib import Path

HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
FENCE = re.compile(r"^\s*(```|~~~)")
MARK_START = "<!-- toc -->"
MARK_END = "<!-- /toc -->"


def slugify(text):
    """Якорь как на GitHub: строчные буквы, пробелы в дефисы, знаки убираются."""
    text = text.strip().lower()
    text = re.sub(r"[^\w\- ]", "", text, flags=re.UNICODE)
    return text.replace(" ", "-")


def headings(lines, max_level=3):
    """Заголовки, кроме тех, что внутри блоков кода. Возвращает (уровень, текст, якорь)."""
    found, seen, in_code = [], {}, False
    for line in lines:
        if FENCE.match(line):
            in_code = not in_code
            continue
        if in_code:
            continue
        m = HEADING.match(line)
        if not m or len(m.group(1)) > max_level:
            continue
        level, text = len(m.group(1)), m.group(2).strip()
        slug = slugify(text)
        count = seen.get(slug, 0)
        seen[slug] = count + 1
        anchor = slug if count == 0 else f"{slug}-{count}"
        found.append((level, text, anchor))
    return found


def build_toc(lines, max_level=3):
    items = headings(lines, max_level)
    if not items:
        return ""
    base = min(level for level, _, _ in items)
    return "\n".join(
        f"{'  ' * (level - base)}- [{text}](#{anchor})" for level, text, anchor in items
    )


def insert_toc(content, toc):
    if MARK_START not in content or MARK_END not in content:
        sys.exit(f"В файле нет меток {MARK_START} и {MARK_END}.")
    head, rest = content.split(MARK_START, 1)
    _, tail = rest.split(MARK_END, 1)
    return f"{head}{MARK_START}\n{toc}\n{MARK_END}{tail}"


def main(argv=None):
    parser = argparse.ArgumentParser(description="Оглавление для Markdown по заголовкам")
    parser.add_argument("file", help="Markdown-файл")
    parser.add_argument("--max-level", type=int, default=3, help="до какого уровня заголовков (по умолчанию 3)")
    parser.add_argument("--insert", action="store_true", help="вставить в файл между метками")
    args = parser.parse_args(argv)

    path = Path(args.file)
    if not path.exists():
        sys.exit(f"Файл не найден: {args.file}")
    content = path.read_text(encoding="utf-8")
    toc = build_toc(content.splitlines(), args.max_level)
    if not toc:
        sys.exit("В файле нет заголовков.")

    if args.insert:
        path.write_text(insert_toc(content, toc), encoding="utf-8")
        print(f"Оглавление обновлено: {args.file}")
    else:
        print(toc)


if __name__ == "__main__":
    main()
