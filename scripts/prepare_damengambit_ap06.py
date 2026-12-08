"""Generate AP06 comparisons from the AP05 course and AP04 mechanism coverage."""
import argparse
import hashlib
from pathlib import Path

if __package__:
    from .prepare_damengambit_ap05 import ROOT, build_ap05_draft
else:
    from prepare_damengambit_ap05 import ROOT, build_ap05_draft

from app.knowledge import compile_package
from app.knowledge_strategy_schema import TransferCase, VariantComparison
from app.knowledge_types import Record

CONTENT = ROOT / 'backend/data/knowledge/damengambit-ap06-comparisons.json'
VERSION = '0.3.0-ap06.1'


class ComparisonsContent(Record):
    additional_comparisons: list[VariantComparison]
    transfer_cases: list[TransferCase]


def build_ap06_draft(content=CONTENT):
    data = content.read_bytes()
    curated = ComparisonsContent.model_validate_json(data)
    draft = build_ap05_draft()
    draft.module.version = VERSION
    draft.strategy.artifacts[content.name] = hashlib.sha256(data).hexdigest()
    draft.strategy.comparisons.extend(curated.additional_comparisons)
    draft.strategy.transfer_cases = curated.transfer_cases
    return draft


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    draft = build_ap06_draft()
    compile_package(draft)
    with args.output.open('x') as stream:
        stream.write(draft.model_dump_json(indent=2) + '\n')


if __name__ == '__main__':
    main()
