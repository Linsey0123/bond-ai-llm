ui:
	streamlit run app/ui.py

api:
	uvicorn app.api:app --reload --port 8000

ING=ingestion
RAW=data_raw
ART=data_artifacts

.PHONY: ingest-all ingest-fred ingest-treasury ingest-sifma ingest-finra

ingest-all: ingest-treasury ingest-fred ingest-sifma ingest-finra

ingest-fred:
\tpython $(ING)/fred_series.py

ingest-treasury:
\tpython $(ING)/treasury_yield_curve.py

ingest-sifma:
\tpython $(ING)/sifma_stats.py

ingest-finra:
\tpython $(ING)/finra_corp_trace.py
