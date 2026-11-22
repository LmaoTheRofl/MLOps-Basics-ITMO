# ДЗ 3. DVC и версионирование данных

Собственный генератор синтетических продаж на стандартной библиотеке Python.
`params.json`: `seed=42`, `n_orders=100`. При одинаковых параметрах данные одинаковые.

В dvc.yaml описана цепочка выполнения. Генерация -> расчет -> сводка

- `data/raw.csv` — количество и цена товаров в заказах;
- `data/processed.csv` — выручка каждого заказа (`quantity × unit_price_rub`);
- `reports/metrics.json` — число заказов, товаров, общая выручка и средний чек.

Запуск из `HW_3` (Python 3.12 и uv):

```bash
uv sync --locked
uv run dvc repro
uv run dvc dag
uv run dvc metrics show
uv run dvc status
```

Локальный remote вне репозитория, без облачных сервисов:

```bash
uv run dvc remote add --local --force -d localstorage /tmp/mlops-hw3-dvc-storage
uv run dvc push
uv run dvc pull
```

Это учебное временное хранилище: `/tmp` может очищаться. Для постоянного хранения
замените путь своей папкой. Настройка машины хранится в `.dvc/config.local` вне Git.

Код, `params.json`, `uv.lock`, `dvc.yaml` и `dvc.lock` хранятся в Git;
CSV и метрики — в кэше DVC и remote. Сохранить текущую версию:

```bash
git add .
git commit -m "HW3: DVC pipeline"
```

Для новой версии измените `seed` или `n_orders`, выполните `dvc repro`, `dvc push`
через `uv run` и новый Git-коммит. Для возврата на чистом рабочем дереве:
`git switch --detach <commit>`, `uv sync --locked`, `uv run dvc pull`.
`uv run dvc checkout` восстанавливает данные из уже имеющегося локального кэша.

Результат при `seed=42`: 100 заказов, 500 товаров, выручка **133 817 ₽**,
средний чек **1 338,17 ₽**. Проверены повторный запуск без пересчёта,
побайтовая воспроизводимость, смена seed и восстановление из кэша и remote.
Журнал выполненных стадий с ревизией кода, версиями, параметрами и SHA-256 —
`reports/runs.jsonl` (локальный, вне Git и DVC).
