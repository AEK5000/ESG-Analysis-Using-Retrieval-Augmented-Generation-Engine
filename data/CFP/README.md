# CFP – Carbon Footprint Profile Dokumente

Legen Sie hier Ihre CFP-Dokumente (Carbon Footprint Profile, Nachhaltigkeitsberichte, Treibhausgasbilanzen) ab.

## Unterstützte Dateiformate

| Format | Erweiterung |
|--------|-------------|
| PDF    | `.pdf`      |
| Word   | `.docx`     |
| Text   | `.txt`      |
| Markdown | `.md`     |
| CSV    | `.csv`      |
| Excel  | `.xlsx`, `.xls` |

## Verwendung

Nach dem Ablegen der Dateien laden Sie diese mit dem Batch-Upload-Skript ins ESG-Analysesystem:

```bash
python scripts/load_cfp_folder.py --api-url http://localhost:8000
```

### Optionale Parameter

```bash
python scripts/load_cfp_folder.py \
  --api-url http://localhost:8000 \
  --framework CSRD \
  --document-type report \
  --company-id mein-unternehmen \
  --folder data/CFP
```

## ESG-Klassifizierung

Alle CFP-Dokumente werden automatisch mit folgenden Metadaten indexiert:

- **ESG-Framework**: CSRD (Standard, konfigurierbar)
- **Dokumenttyp**: report
- **ESG-Kategorie**: Environmental (automatisch erkannt)

## Abfragebeispiele nach dem Upload

- "Wie hoch sind unsere Scope-1-Emissionen?"
- "Welche Reduktionsziele haben wir für 2030?"
- "Wie viel CO2 emittieren wir durch Dienstreisen (Scope 3)?"
- "Entspricht unser Carbon Footprint den CSRD-Anforderungen?"
