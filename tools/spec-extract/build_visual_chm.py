#!/usr/bin/env python3
"""Сборка автономной справки HTML Help со статическими схемами."""

# OpenJ7 Documentation Builder
# Copyright (C) 2026 Constantin Veltmann
# Licensed under the GNU General Public License, version 3 or later.

from __future__ import annotations

import argparse
import html
import importlib.util
import json
import re
import shutil
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import unquote, urlsplit

import markdown
import engineering_flow


def load_reader():
    path = Path(__file__).with_name("build_chm_pages.py")
    spec = importlib.util.spec_from_file_location("openj7_chm_pages", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def esc(value):
    return html.escape(str(value), quote=True)


def cp1251(path, text):
    # Числовые HTML-ссылки сохраняют символы, отсутствующие в Windows-1251.
    # Исторические обозначения другого ЭБУ не включаются в выпуск CHM.
    text = re.sub(r"M86A MAP/dynamic-injector model не подменяет J7ESA расчёт\.\s*", "", text, flags=re.I)
    text = re.sub(r"m86a?", "референсная система", text, flags=re.I)
    path.write_bytes(text.encode("cp1251", errors="xmlcharrefreplace"))


def header(title):
    return ('<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 4.01 Transitional//EN">\n'
            '<html><head><meta http-equiv="Content-Type" content="text/html; charset=windows-1251">'
            f'<title>{esc(title)}</title><style>'
            'body{font:10pt Verdana,Arial,sans-serif;color:#111;background:white;margin:16px}'
            'h1{font-size:16pt;color:#183b61}h2{font-size:12pt;color:#183b61}'
            'table{border-collapse:collapse;margin:12px 0}td,th{border:1px solid #999;padding:5px;vertical-align:top}'
            'th{background:#e4ebf3;text-align:left}img.diagram{display:block;border:0;margin:12px 0}'
            'code,pre{font-family:Consolas,monospace}pre{white-space:pre-wrap}</style></head><body>')


def obj(label, local=None):
    target = f'<param name="Local" value="{esc(local)}">' if local else ""
    return f'<li><object type="text/sitemap"><param name="Name" value="{esc(label)}">{target}</object>'


def html_table(headers, rows):
    head = "<tr>" + "".join(f"<th>{esc(value)}</th>" for value in headers) + "</tr>"
    body = "".join("<tr>" + "".join(f"<td>{esc(value)}</td>" for value in row) + "</tr>"
                    for row in rows)
    return "<table>" + head + body + "</table>"


def resolve_links(rendered, ids):
    known = {item_id.lower(): item_id for item_id in ids}

    def replace(match):
        destination = html.unescape(match.group(1))
        label = match.group(2)
        parts = urlsplit(destination)
        if parts.scheme in ("http", "https", "mailto"):
            return match.group(0)
        fragment = unquote(parts.fragment).lower()
        target = next((value for key, value in known.items()
                       if fragment == key or fragment.startswith(key + "--")), None)
        if target:
            return f'<a href="{esc(target)}.html">{label}</a>'
        # Ссылка на исследовательский файл вне CHM не должна вести в никуда.
        return f'<span title="{esc(destination)}">{label}</span>'

    return re.sub(r'<a href="([^"]+)">(.*?)</a>', replace, rendered, flags=re.S)


def source_reference_items(items):
    """Оставляет только элементы с адресом, исходным файлом и reference-именем."""
    def present(value):
        return value is not None and str(value).strip().lower() not in ("", "null", "none")

    return [item for item in items
            if present(item.metadata.get("address_bin"))
            and present(item.metadata.get("source_file"))
            and present(item.metadata.get("reference_name"))]


def build(root, output, compiler, reference, diagrams):
    if not reference:
        # Нельзя выпускать CFG-дизассемблер под видом поведенческих схем.
        # Сборку открыть только после подключения проверенного логического
        # рендерера для всей когорты и проверки переводов и ссылок.
        raise RuntimeError("OpenJ7 CHM временно заблокирован: 211 поведенческих схем ещё не проверены")
    reader = load_reader()
    spec_root = root / "docs" / "spec"
    ids = set(json.loads((spec_root / "chm-prep-baseline.json").read_text(encoding="utf-8"))["cohort_item_ids"])
    items = reader.read_items(spec_root, ids)
    name_index_path = spec_root / "_generated" / "j7esa-name-index.json"
    name_index = json.loads(name_index_path.read_text(encoding="utf-8")) if name_index_path.is_file() else {}
    source_functions = {entry["id"]: entry for entry in name_index.get("functions", [])}
    source_tables = {entry["id"]: entry for entry in name_index.get("resource_tables", [])}
    source_variables = {entry["id"]: entry for entry in name_index.get("resource_variables", [])}
    if len(items) != len(ids):
        raise ValueError(f"Несовпадение когорты: {len(items)} / {len(ids)}")
    if reference:
        items = source_reference_items(items)
        if not items:
            raise ValueError("J7ESA CHM: не найдено исходно-привязанных тем")
    diagrams = diagrams or root / "docs" / "chm" / "assets" / "diagrams"
    if reference:
        missing = [i.item_id for i in items if not (diagrams / (i.item_id + ".png")).is_file()]
        if missing:
            raise FileNotFoundError("Нет PNG: " + ", ".join(missing))
    if output.exists():
        raise FileExistsError(f"Каталог уже существует: {output}")
    site = output / "site"
    (site / "diagrams").mkdir(parents=True)
    if reference:
        source_license = root.parent / "j7esa-v0.4.9-git" / "LICENSE"
        if not source_license.is_file():
            raise FileNotFoundError(f"Не найдена лицензия источника J7ESA: {source_license}")
        shutil.copy2(source_license, site / "J7ESA-LICENSE.txt")
    if reference:
        for item in items:
            shutil.copy2(diagrams / (item.item_id + ".png"), site / "diagrams")
    functional_diagram = diagrams / "upstream-heater.png"
    if functional_diagram.is_file() and reference:
        shutil.copy2(functional_diagram, site / "diagrams")
    cutoff_diagram = diagrams / "cutoff-scope.png"
    cylinder_diagram = diagrams / "cutoff-cylinder.png"
    compatible_diagram = diagrams / "cutoff-j7esa.png"
    if compatible_diagram.is_file() and reference:
        shutil.copy2(compatible_diagram, site / "diagrams")
    groups = defaultdict(list)
    for item in items:
        groups[item.module].append(item)
    reference_pages = {}
    item_flow_pages = {}
    math_flows = []
    manual_maps = {}
    if not reference:
        for lang in ("ru", "en"):
            (site / lang).mkdir()
        math_flows = engineering_flow.render_math_pages(root, site, header)
        manual_maps = engineering_flow.render_functional_maps(root, site, reference_pages, source_functions)
    toc = ['<!DOCTYPE HTML PUBLIC "-//IETF//DTD HTML//EN">',
           '<html><head><meta http-equiv="Content-Type" content="text/html; charset=windows-1251"></head><body><ul>']
    title = "J7ESA Reference" if reference else "OpenJ7 Reference"
    toc.append(obj(title, "site/index.html") + "</li>")
    for lang in ("ru", "en"):
        folder = site / lang
        folder.mkdir(exist_ok=True)
        toc.append(obj("Русский" if lang == "ru" else "English") + "<ul>")
        if not reference:
            toc.append(obj("Функции OpenJ7 на C" if lang == "ru" else "OpenJ7 C functions",
                           f"site/{lang}/openj7-c-functions.html") + "</li>")
        if not reference and name_index:
            heading = "Имена J7ESA: функции и калибровки" if lang == "ru" else "J7ESA names: functions and calibrations"
            toc.append(obj(heading, f"site/{lang}/j7esa-names.html") + "</li>")
            page = header(heading) + f"<h1>{esc(heading)}</h1>"
            if lang == "en":
                page += "<p>RU: calibration display labels are preserved from the original .j7 file.</p>"
            page += "<h2>Functions: exact CFG entry to source symbol</h2>"
            function_rows = [(entry["id"], entry["entry"], entry.get("name") or "no name established",
                              " / ".join(entry.get("aliases", [])) or "none", entry["status"])
                             for entry in name_index.get("functions", [])]
            page += html_table(("OpenJ7 ID", "Entry", "Preferred source symbol", "All entry labels", "Mapping status"), function_rows)
            page += "<h2>Calibration table resources</h2>"
            table_rows = []
            for entry in name_index.get("resource_tables", []):
                labels = "; ".join(f"{candidate['name']} ({candidate['address']})"
                                    for candidate in entry.get("j7_entries", []))
                table_rows.append((entry["id"], entry["module"], entry["location"],
                                   labels or "address only; no exact .j7 label"))
            page += html_table(("Resource ID", "Module", "Address/object", ".j7 display label"), table_rows)
            page += "<h2>CODE addresses used by SPEC contracts</h2>"
            code_rows = [(entry["address"], "; ".join(entry.get("j7_names", [])) or "no exact .j7 entry")
                         for entry in name_index.get("code_references", [])]
            page += html_table(("CODE address", ".j7 display label"), code_rows)
            page += "<h2>Runtime variables with exact source aliases</h2>"
            variable_rows = []
            for entry in name_index.get("resource_variables", []):
                aliases = " / ".join(entry.get("source_names", [])) or "address only; no safe source alias"
                variable_rows.append((entry["id"], entry["module"], entry["location"], aliases))
            page += html_table(("Resource ID", "Module", "Address/object", "Source alias"), variable_rows)
            cp1251(folder / "j7esa-names.html", page + "</body></html>")
        if (reference and compatible_diagram.is_file()) or "cutoff-j7esa" in manual_maps:
            heading = "Отсечка топлива J7ESA — глобальный алгоритм" if lang == "ru" else "J7ESA fuel cut — global algorithm"
            toc.append(obj(heading, f"site/{lang}/cutoff-j7esa.html") + "</li>")
            page = header(heading) + f"<h1>{esc(heading)}</h1>"
            if lang == "en":
                page += "<p>RU: исходный алгоритм J7ESA; подробное описание приведено на русском языке.</p>"
            page += ('<p>Базовая реализация J7ESA: общий запрос глобального прекращения подачи топлива. '
                     'Эта страница относится к J7ESA и не содержит OpenJ7-расширения поцилиндрового '
                     'отключения или флагов выбора. Побочные эффекты общего пути показаны без утверждения их порядка.</p>')
            page += ('<img class="diagram" src="../diagrams/cutoff-j7esa.png" alt="Compatible fuel cut">'
                     if reference else manual_maps["cutoff-j7esa"])
            page += ('<div id="contract"></div><table><tr><th>Основной предел</th><td>XDATA F9A6.</td></tr>'
                     '<tr><th>Вторичный предел</th><td>XDATA F9B7; ограничивается основным пределом.</td></tr>'
                     '<tr><th>Общий путь</th><td>Обнуление F987–F988 и FF51–FF52 с обновлением состояния.</td></tr></table>'
                     '<p>В OpenJ7 описываются отдельно выбранные расширения; их алгоритмы не входят в справку J7ESA.</p>')
            if not reference:
                contract = (spec_root / "j7esa" / "fuel-cut.md").read_text(encoding="utf-8")
                page += markdown.markdown(contract, extensions=["tables", "fenced_code"])
            page += '</body></html>'
            cp1251(folder / "cutoff-j7esa.html", page)
        has_extensions = bool(manual_maps.get("cutoff-scope") or manual_maps.get("cutoff-cylinder")) and not reference
        if has_extensions:
            heading = "Расширения OpenJ7" if lang == "ru" else "OpenJ7 extensions"
            toc.append(obj(heading) + "<ul>")
        if "cutoff-scope" in manual_maps and not reference:
            heading = "Обычная отсечка и Launch Control" if lang == "ru" else "Rev limiter and Launch Control"
            toc.append(obj(heading, f"site/{lang}/cutoff-scope.html") + "</li>")
            page = header(heading) + f"<h1>{esc(heading)}</h1>"
            if lang == "en":
                page += "<p>RU: подробное описание приведено на русском языке.</p>"
            page += ('<p>Контракт OpenJ7: обычная отсечка и Launch Control '
                     'имеют независимые условия и отдельные флаги выбора отключения.</p>')
            page += manual_maps["cutoff-scope"]
            page += ('<div id="contract"></div><table><tr><th>Режим</th><th>Отдельный флаг</th><th>Выбор</th></tr>'
                     '<tr><td>Превышение оборотов</td><td>Область обычной отсечки</td><td>Все цилиндры / поцилиндрово</td></tr>'
                     '<tr><td>Launch Control</td><td>Область Launch Control</td><td>Все цилиндры / поцилиндрово</td></tr></table>'
                     '<p>Оба флага по умолчанию выбирают отключение всех цилиндров. Предпочтительна '
                     'настройка в образе прошивки; при нехватке ресурсов допустимы независимые '
                     'условия компиляции. При недостоверной фазе используется глобальное отключение.</p>'
                     '<p>Эта схема показывает только выбор области действия. Полный контракт '
                     'поцилиндровой последовательности, задержек, fallback и восстановления '
                     'приведён на отдельной странице.</p>'
                     '<p>Совместимый глобальный вариант формирует общий запрос на прекращение подачи топлива; '
                     'фактическое отключение выходов и восстановление ещё требуют проверки.</p></body></html>')
            cp1251(folder / "cutoff-scope.html", page)
        if "cutoff-cylinder" in manual_maps and not reference:
            heading = "Поцилиндровая отсечка — контракт OpenJ7" if lang == "ru" else "Per-cylinder cut — OpenJ7 contract"
            toc.append(obj(heading, f"site/{lang}/cutoff-cylinder.html") + "</li>")
            page = header(heading) + f"<h1>{esc(heading)}</h1>"
            if lang == "en":
                page += "<p>RU: detailed contract below is in Russian.</p>"
            page += ('<p>Нормативный контракт задаёт независимые триггеры over-rev и Launch, '
                     'отдельные scope-флаги, безопасный fallback, задержки переходов, состояние '
                     'каждого цилиндра и порядок применения к compare-событиям.</p>')
            page += manual_maps["cutoff-cylinder"] + '<div id="contract"></div>'
            contract_path = root / "docs" / "spec" / "openj7-extensions" / "per-cylinder-cutoff.md"
            contract = contract_path.read_text(encoding="utf-8")
            contract = re.sub(r"^# .*?(?:\r?\n)+", "", contract, count=1)
            page += markdown.markdown(contract, extensions=["tables", "fenced_code"]) + "</body></html>"
            cp1251(folder / "cutoff-cylinder.html", page)
        if has_extensions:
            toc.append("</ul></li>")
        if (reference and functional_diagram.is_file()) or "upstream-heater" in manual_maps:
            heading = "Нагреватель первого ДК — алгоритм J7ESA" if lang == "ru" else "Upstream oxygen heater — J7ESA algorithm"
            toc.append(obj(heading, f"site/{lang}/upstream-heater.html") + "</li>")
            intro = ("Схема построена по исходным ветвям RESET_0 и диагностике DA10. Она показывает программный запрос и состояния; "
                     "это не измерение сопротивления датчика и не осциллограмма силового выхода.")
            page = header(heading) + f"<h1>{esc(heading)}</h1><p>{esc(intro)}</p>"
            page += ('<img class="diagram" src="../diagrams/upstream-heater.png" alt="Heater functional overview">'
                     if reference else manual_maps["upstream-heater"])
            page += ('<div id="contract"></div><table><tr><th>Команда нагревателя</th><td>XDATA F9A8.4, передаваемый вместе с группой каналов 9–16.</td></tr>'
                     '<tr><th>Измерение ДК</th><td>Отдельный аналоговый вход XP1.18 / C509 P7.2 на схеме R11/124; АЦП измеряет напряжение, не сопротивление нагревателя.</td></tr>'
                     '<tr><th>Силовой путь</th><td>На схеме R11/124 XP1.48 связан с DA10/TLE6240 OUT13. Это отдельная цепь управления.</td></tr>'
                     '<tr><th>Исходные имена</th><td>RESET_0, READ_DIAG_DA10, DIAG_DEVICE, GET_2D_INTERPOLATION, SET_OUT_PIN_STATE; калибровки 5F87, 5F89, 5F8A, 5F93, 5F99 и 7F8E.</td></tr></table>')
            if not reference:
                contract = (spec_root / "j7esa" / "heater.md").read_text(encoding="utf-8")
                page += markdown.markdown(contract, extensions=["tables", "fenced_code"])
            page += "</body></html>"
            cp1251(folder / "upstream-heater.html", page)
        for module, members in sorted(groups.items()):
            module_title = (members[0].metadata.get("module_title", module) if lang == "ru"
                            else reader.MODULE_TITLES_EN.get(module, module))
            toc.append(obj(module_title) + "<ul>")
            for item in members:
                name = item.metadata.get("reference_name") if reference else item.title
                name = name or item.item_id
                label = f"{name} — {item.item_id}"
                local = f"site/{lang}/{item.item_id}.html"
                toc.append(obj(label, local) + "</li>")
                rows = [("ID", item.item_id), ("Статус" if lang == "ru" else "Status", item.metadata.get("status", "не указан")),
                        ("Модуль" if lang == "ru" else "Module", module_title)]
                if not reference:
                    function = source_functions.get(item.metadata.get("openj7_name", ""), {})
                    if function.get("name"):
                        rows.append(("Исходная функция J7ESA", function["name"]))
                    table_ids = re.findall(r"MOD[0-9A-F]{2}_TBL\d+", item.metadata.get("tables", ""))
                    table_labels = []
                    for table_id in dict.fromkeys(table_ids):
                        table = source_tables.get(table_id, {})
                        for entry in table.get("j7_entries", []):
                            table_labels.append(f"{table_id}: {entry['name']} ({entry['address']})")
                    if table_labels:
                        rows.append(("Калибровки J7ESA из .j7", "; ".join(table_labels)))
                    variable_ids = re.findall(r"MOD[0-9A-F]{2}_VAR\d+", item.metadata.get("vars", ""))
                    variable_labels = []
                    for variable_id in dict.fromkeys(variable_ids):
                        variable = source_variables.get(variable_id, {})
                        if variable.get("source_names"):
                            variable_labels.append(f"{variable_id}: {' / '.join(variable['source_names'])}")
                    if variable_labels:
                        rows.append(("Исходные переменные J7ESA", "; ".join(variable_labels)))
                table = "<table>" + "".join(f"<tr><th>{esc(k)}</th><td>{esc(v)}</td></tr>" for k, v in rows) + "</table>"
                page = header(label) + f"<h1>{esc(name)}</h1>"
                if reference:
                    page += (f'<h2>Блок-схема</h2><img class="diagram" src="../diagrams/{esc(item.item_id)}.png" '
                             f'alt="{esc(item.item_id)}">')
                elif item.item_id in item_flow_pages:
                    flow_url = item_flow_pages[item.item_id]
                    page += ('<h2>Интерактивная схема эталонной функции</h2>'
                             '<p>Показаны операции reference BIN J7ESA; это не исходный C OpenJ7. '
                             'Узлы и переходы доступны по нажатию.</p>'
                             f'<p><a href="{esc(flow_url)}">Открыть схему целиком</a></p>'
                             f'<iframe title="Интерактивная схема" src="{esc(flow_url)}" '
                             'style="width:100%;height:650px;border:1px solid #999"></iframe>')
                else:
                    page += ('<h2>Схема</h2><p>Для этого раздела не установлена единственная CFG-функция; '
                             'схема отдельных операций пока не построена. Ниже сохранён контракт.</p>')
                page += table + f'<h2>{"Описание и ограничения" if lang == "ru" else "Details and limitations (RU)"}</h2>'
                body = markdown.markdown(item.body, extensions=["tables", "fenced_code"])
                page += resolve_links(body, ids) + "</body></html>"
                cp1251(folder / (item.item_id + ".html"), page)
            toc.append("</ul></li>")
        toc.append("</ul></li>")
    toc.append("</ul></body></html>")
    license_note = ('J7ESA source: LGPL-3.0. <a href="J7ESA-LICENSE.txt">License text</a>.'
                    if reference else "OpenJ7 documentation.")
    cp1251(site / "index.html", header(title) + f"<h1>{esc(title)}</h1><p>{len(items)} исходно-привязанных тем / source-linked topics</p><p>{license_note}</p></body></html>")
    cp1251(output / "index.hhc", "\n".join(toc))
    # Отдельный индекс без искусственного добавления ссылок на отсутствующие страницы.
    index = ['<html><head><meta http-equiv="Content-Type" content="text/html; charset=windows-1251"></head><body><ul>']
    for item in items:
        name = (item.metadata.get("reference_name") if reference else item.title) or item.item_id
        index.append(obj(name, f"site/ru/{item.item_id}.html") + "</li>")
    if not reference:
        for flow in math_flows:
            name = flow.function.decl.name
            index.append(obj(name, f"site/ru/c-{name}.html") + "</li>")
    cp1251(output / "index.hhk", "\n".join(index + ["</ul></body></html>"]))
    filename = "J7ESA-Reference.chm" if reference else "OpenJ7.chm"
    files = [p.relative_to(output).as_posix() for p in sorted(site.rglob("*")) if p.is_file()]
    project = output / "visual.hhp"
    cp1251(project, "\n".join(["[OPTIONS]", "Compatibility=1.1 or 1.1.0", f"Compiled file={filename}",
        "Contents file=index.hhc", "Index file=index.hhk", "Default topic=site/index.html", f"Title={title}",
        "Language=0x419 Russian", "Full-text search=Yes", "Binary TOC=Yes", "", "[FILES]", *files, ""]))
    result = subprocess.run([str(compiler), str(project)], cwd=output, capture_output=True, text=True, errors="replace")
    help_file = output / filename
    expected_exit = 1 if compiler.name.lower() == "hhc.exe" else 0
    if result.returncode != expected_exit or not help_file.is_file() or not help_file.stat().st_size:
        raise RuntimeError(f"HTML Help compiler exit={result.returncode}: {result.stdout}\n{result.stderr}")
    extra = 2 * (int(functional_diagram.is_file()) + int(cutoff_diagram.is_file() and not reference)
                 + int(cylinder_diagram.is_file() and not reference)
                 + int(compatible_diagram.is_file()))
    print(f"{filename}: items={len(items)} cfg_functions={len(reference_pages)} mapped_items={len(item_flow_pages)} c_functions={len(math_flows)} functional={extra // 2} bytes={help_file.stat().st_size}")
    if reference:
        print(f"reference_name available: {sum(bool(i.metadata.get('reference_name')) for i in items)}/{len(items)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--compiler", type=Path, required=True)
    parser.add_argument("--reference", action="store_true")
    parser.add_argument("--diagrams", type=Path)
    args = parser.parse_args()
    build(args.root.resolve(), args.output.resolve(), args.compiler.resolve(), args.reference, args.diagrams)


if __name__ == "__main__":
    main()
