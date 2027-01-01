# Comandos estandarizados del proyecto.
# Usage: make <target>. Ver `make help` para la lista.

PYTHON ?= python3

.PHONY: help install test cotejo web clean

help:
	@echo "Targets: install | test | cotejo | web | clean"

install:
	$(PYTHON) -m pip install -r requirements.txt

test:
	$(PYTHON) -m unittest discover -s tests -v

cotejo:
	$(PYTHON) scripts/cotejo_fase3.py

web:
	$(PYTHON) scripts/preparar_datos_web.py

clean:
	rm -rf .pytest_cache scripts/__pycache__ tests/__pycache__
