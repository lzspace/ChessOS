"""Export the AP04 editorial catalogue from a checked AP03 course draft."""
import argparse
import json
from pathlib import Path

from prepare_damengambit_ap03 import build_draft

from app.knowledge import compile_package
from app.knowledge_mechanisms import build_library
from app.knowledge_schema import DraftPackage


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--draft', type=Path, help='Existing AP03 JSON draft to check and export.')
    args = parser.parse_args()
    draft = DraftPackage.model_validate_json(args.draft.read_bytes()) if args.draft else build_draft()
    if draft.strategy is None:
        parser.error('Die Kursfassung enthält keinen Strategieentwurf.')
    compile_package(draft)
    version = dict(module_id=draft.module.id, title=draft.module.title, version=draft.module.version, status='draft')
    library = dict(version=version, **build_library(draft.strategy.model_dump()))
    with args.output.open('x') as stream:
        json.dump(library, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


if __name__ == '__main__':
    main()
