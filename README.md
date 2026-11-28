# datamining-lab1

Лабораторная работа №1: граф информационно-аналитических веб-ресурсов  
о металлургической промышленности РФ и ближнего зарубежья.

## Что делает

1. Загружает ≥25 веб-ресурсов (`requests`)
2. Извлекает текст (`BeautifulSoup` + `lxml`)
3. Достаёт ключевые термины (`rutermextract`)
4. Строит граф связей по общим терминам (DOT)
5. Сохраняет JSON + `.dot` (опционально SVG)

## Установка

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Запуск

```bash
python main.py --out output
python main.py --min-shared 2 --out output --render
```

## Результат

- `output/metallurgy_graph.json` — ресурсы, термины, рёбра
- `output/metallurgy_graph.dot` — граф на языке DOT
- `output/metallurgy_graph.svg` — если указан `--render` и установлен Graphviz
