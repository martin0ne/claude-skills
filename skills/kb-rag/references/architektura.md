# kb-rag — architektura i decyzje

## Decyzja: lexical BM25 zamiast embeddingów (compose-check + 0 PLN)

| Kryterium | BM25 (wybrane) | Embeddingi |
|---|---|---|
| Koszt | 0 PLN, zero API | API (płatne) albo lokalny model (LM Studio — zależność, RAM) |
| Zależności | czysty Python stdlib | biblioteki + model + serwer |
| Utrzymanie | zero (low-maintenance > elegance) | wersje modeli, indeks binarny |
| Jakość na korpusach domenowych | dobra — terminologia (JPK, KSeF, NIP, VAT-7) jest leksykalna, nie semantyczna | lepsza na parafrazach pojęciowych |
| Provenance | naturalny (chunk = plik:linie) | taki sam |

Korpusy docelowe (dokumentacja projektu/klienta, setki plików max) są małe i terminologiczne — semantyczny recall embeddingów nie uzasadnia kosztu utrzymania. Generacja i tak jest po stronie Claude'a w sesji, który dostaje chunki i może poprosić o kolejne zapytanie (iteracyjny retrieval > jednorazowy semantyczny strzał).

**Ścieżka rozbudowy** (gdy korpus urośnie lub parafrazy zaczną gubić): embeddingi przez LM Studio (lokalny serwer OpenAI-compatible, 0 PLN) jako drugi scorer obok BM25 — architektura na to pozwala (scoring jest odseparowany w `bm25_search`).

## Polska fleksja: prefix-matching zamiast stemmera

Brak dobrego stemmera PL w stdlib. Zamiast tego dwukierunkowe dopasowanie prefiksowe przy min. 5 wspólnych znakach: zapytanie „faktura" trafia „faktury/fakturze/faktur", „podatkowy" trafia „podatki/podatku". Termy <5 znaków: tylko exact match (chroni przed szumem). Termy rozszerzone są scorowane jako grupa (wspólne df), żeby fleksja nie zawyżała IDF.

## Chunking

Granice: nagłówki markdown (`#`) LUB limit ~50 linii / ~450 słów. Chunk niesie `(plik, start_line, end_line)` — provenance jest strukturalne, nie doklejane. Tekst chunka czytany z dysku przy prezentacji (indeks trzyma tylko tf), więc cache jest mały i nie duplikuje treści.

## Indeks

`.kb-rag-index.json` w korpusie: manifest plików (mtime) + tf per chunk + df + avgdl. Walidacja cache = porównanie manifestu; jakakolwiek zmiana → pełny rebuild (korpusy małe, prostota > inkrementalność). Skip: katalogi ukryte, `.git`, `node_modules` itp.; pliki >2 MB.

## Ograniczenia (jawne)

- Leksykalny: parafraza pojęciowa wymaga 2-3 wariantów zapytania (workflow krok 4).
- Tekstowe formaty (md/txt/rst/csv/org/adoc + `--ext`); PDF wymaga wcześniejszej konwersji (`pdftotext`).
- BM25 bez pozycyjności — frazy wielowyrazowe scorowane jako worek słów.
