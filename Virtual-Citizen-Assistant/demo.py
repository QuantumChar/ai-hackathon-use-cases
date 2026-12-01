"""Offline search demonstration using the Washington training dataset."""

import argparse
import json
from pathlib import Path


DATA_PATH = Path(__file__).parent / "assets" / "sample_data" / "city_services_data.json"


def search_documents(documents: list[dict], query: str) -> list[dict]:
    terms = query.casefold().split()
    if not terms:
        return []
    return [
        document
        for document in documents
        if any(
            term in f"{document['title']} {document['content']} {document['category']}".casefold()
            for term in terms
        )
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--query", default="Basic Food", help="Training search text")
    args = parser.parse_args()

    documents = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    results = search_documents(documents, args.query)
    print("Offline training mock; verify current information at the linked official source.")
    if not results:
        print("No matching training documents. Consult the relevant agency's official website.")
        return
    for document in results:
        print(f"\n{document['title']}\n{document['content']}\n{document['source_url']}")


if __name__ == "__main__":
    main()
