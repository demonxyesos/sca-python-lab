"""Local component inventory formatter used as the student's Python project."""
import importlib.metadata
import json
from pathlib import Path

import click
import requests
import yaml
from jinja2 import Environment, select_autoescape
from packaging.requirements import Requirement
from rich.console import Console
from rich.table import Table


@click.command()
@click.option("--requirements", default="requirements.txt", type=click.Path(exists=True))
@click.option("--output", default="inventory.html", type=click.Path())
@click.option("--check-latest", is_flag=True, help="Optionally query public PyPI metadata.")
def main(requirements, output, check_latest):
    rows = []
    for raw in Path(requirements).read_text(encoding="utf-8").splitlines():
        raw = raw.strip()
        if not raw or raw.startswith("#"):
            continue
        req = Requirement(raw)
        installed = importlib.metadata.version(req.name)
        latest = "не запрашивалась"
        if check_latest:
            response = requests.get(f"https://pypi.org/pypi/{req.name}/json", timeout=20)
            response.raise_for_status()
            latest = response.json()["info"]["version"]
        rows.append({"name": req.name, "installed": installed, "latest": latest})
    table = Table("Компонент", "Версия", "Актуальная версия")
    for row in rows:
        table.add_row(row["name"], row["installed"], row["latest"])
    Console().print(table)
    environment = Environment(autoescape=select_autoescape(default=True))
    template = environment.from_string('''<!doctype html><html lang="ru"><meta charset="utf-8">
<title>Состав Python-приложения</title><style>body{font:18px system-ui;max-width:900px;margin:50px auto}
td,th{padding:10px;border-bottom:1px solid #ddd;text-align:left}</style>
<h1>Состав Python-приложения</h1><p>Инвентаризация зависимостей; это не отчет сканера.</p>
<table><tr><th>Компонент</th><th>Установлено</th><th>Последняя версия</th></tr>
{% for r in rows %}<tr><td>{{ r.name }}</td><td>{{ r.installed }}</td><td>{{ r.latest }}</td></tr>{% endfor %}</table></html>''')
    Path(output).write_text(template.render(rows=rows), encoding="utf-8")
    Path(output).with_suffix(".yaml").write_text(yaml.safe_dump(rows, allow_unicode=True), encoding="utf-8")


if __name__ == "__main__":
    main()
