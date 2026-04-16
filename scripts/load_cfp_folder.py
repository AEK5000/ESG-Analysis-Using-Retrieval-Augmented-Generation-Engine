"""
Batch-Upload-Skript: Lädt alle Dateien aus einem Ordner (Standard: data/CFP/) ins ESG-Analysesystem.

Verwendung:
    python scripts/load_cfp_folder.py
    python scripts/load_cfp_folder.py --api-url http://localhost:8000 --folder data/CFP
    python scripts/load_cfp_folder.py --framework GRI --company-id muster-gmbh
"""

import argparse
import os
import sys
from pathlib import Path

import requests

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md", ".csv", ".xlsx", ".xls"}

MIME_TYPES = {
    ".pdf": "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".txt": "text/plain",
    ".md": "text/markdown",
    ".csv": "text/csv",
    ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    ".xls": "application/vnd.ms-excel",
}


def upload_file(api_url: str, file_path: Path, framework: str, document_type: str, company_id: str) -> dict:
    ext = file_path.suffix.lower()
    mime = MIME_TYPES.get(ext, "application/octet-stream")

    with open(file_path, "rb") as f:
        response = requests.post(
            f"{api_url}/api/v1/upload",
            files={"file": (file_path.name, f, mime)},
            data={
                "esg_framework": framework,
                "document_type": document_type,
                "company_id": company_id,
            },
            timeout=120,
        )
    response.raise_for_status()
    return response.json()


def main():
    parser = argparse.ArgumentParser(description="CFP-Dokumente batch-weise ins ESG-System hochladen")
    parser.add_argument("--api-url", default="http://localhost:8000", help="Basis-URL der ESG-API")
    parser.add_argument("--folder", default="data/CFP", help="Ordner mit CFP-Dokumenten")
    parser.add_argument("--framework", default="CSRD", help="ESG-Framework (CSRD, GRI, SASB, TCFD, EU_Taxonomy, SEC_Climate)")
    parser.add_argument("--document-type", default="report", help="Dokumenttyp (policy, report, regulation, standard, guidance)")
    parser.add_argument("--company-id", default="", help="Unternehmens-ID für Metadaten")
    args = parser.parse_args()

    folder = Path(args.folder)
    if not folder.is_dir():
        print(f"Fehler: Ordner '{folder}' nicht gefunden.", file=sys.stderr)
        sys.exit(1)

    files = [f for f in folder.iterdir() if f.is_file() and f.suffix.lower() in SUPPORTED_EXTENSIONS]
    if not files:
        print(f"Keine unterstützten Dateien in '{folder}' gefunden.")
        print(f"Unterstützte Formate: {', '.join(sorted(SUPPORTED_EXTENSIONS))}")
        sys.exit(0)

    print(f"ESG-Analysesystem: {args.api_url}")
    print(f"Ordner:            {folder.resolve()}")
    print(f"Framework:         {args.framework}")
    print(f"Dokumenttyp:       {args.document_type}")
    print(f"Unternehmen:       {args.company_id or '(nicht angegeben)'}")
    print(f"Gefundene Dateien: {len(files)}")
    print("-" * 60)

    results = {"success": [], "failed": []}

    for file_path in sorted(files):
        print(f"  Lade hoch: {file_path.name} ... ", end="", flush=True)
        try:
            result = upload_file(
                api_url=args.api_url,
                file_path=file_path,
                framework=args.framework,
                document_type=args.document_type,
                company_id=args.company_id,
            )
            chunks = result.get("chunks_created", "?")
            doc_id = result.get("document_id", "?")
            print(f"OK  (ID: {doc_id}, Chunks: {chunks})")
            results["success"].append(file_path.name)
        except requests.HTTPError as e:
            print(f"FEHLER HTTP {e.response.status_code}: {e.response.text[:120]}")
            results["failed"].append(file_path.name)
        except Exception as e:
            print(f"FEHLER: {e}")
            results["failed"].append(file_path.name)

    print("-" * 60)
    print(f"Erfolgreich: {len(results['success'])} / {len(files)}")
    if results["failed"]:
        print(f"Fehlgeschlagen ({len(results['failed'])}):")
        for name in results["failed"]:
            print(f"  - {name}")
        sys.exit(1)
    else:
        print("Alle Dokumente erfolgreich hochgeladen und werden indexiert.")


if __name__ == "__main__":
    main()
