"""Writes the column docs of the benchfiles models: models/w4/schema.yml and
models/static/schema.yml. The Dockerfile runs it while it builds the image, so the
repository does not carry the generated YAML. The docs make dbt's parse cache
about 48 MB, the large file of the worker baseline's W4 workload. The text is
seeded, so every build writes the same bytes."""
import pathlib
import random

CHANGING = 50
STATIC = 50
COLUMNS = 100
DESC_BYTES = 2240
WORDS = ['order', 'customer', 'amount', 'region', 'revenue', 'fee', 'currency', 'invoice', 'ledger', 'balance', 'account', 'channel', 'campaign', 'cohort', 'session', 'device', 'payment', 'refund', 'shipment', 'warehouse', 'supplier', 'product', 'category', 'margin', 'discount', 'tax', 'period', 'quarter', 'forecast', 'target', 'segment']


def description(rng, size):
    words, length = [], 0
    while length < size:
        w = rng.choice(WORDS)
        words.append(w)
        length += len(w) + 1
    return " ".join(words)[:size]


def model_docs(rng, name):
    lines = ["  - name: " + name, '    description: "' + description(rng, DESC_BYTES) + '"', "    columns:"]
    for j in range(COLUMNS):
        lines.append("      - name: c%03d" % j)
        lines.append('        description: "' + description(rng, DESC_BYTES) + '"')
    return lines


def main():
    rng = random.Random(42)
    for folder, prefix, count in (("w4", "w4_m", CHANGING), ("static", "w4_s", STATIC)):
        lines = ["version: 2", "models:"]
        for i in range(count):
            lines += model_docs(rng, "%s%02d" % (prefix, i))
        pathlib.Path("models", folder, "schema.yml").write_text("\n".join(lines) + "\n", encoding="utf-8")


main()
