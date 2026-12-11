# Makefile — thin shim over run.py (ADR 0009).
# `make all` == `python3 run.py all`. Kept in sync with run.py's STAGES.

PY := python3

.PHONY: all data sql metrics excel simulate experiment sizing app test

all:
	$(PY) run.py all

data:
	$(PY) run.py data

sql:
	$(PY) run.py sql

metrics:
	$(PY) run.py metrics

excel:
	$(PY) run.py excel

simulate:
	$(PY) run.py simulate

experiment:
	$(PY) run.py experiment

sizing:
	$(PY) run.py sizing

app:
	$(PY) run.py app

test:
	$(PY) run.py test
