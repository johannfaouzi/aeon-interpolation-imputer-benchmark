PYTHON ?= python
N_JOBS ?= 4
RESAMPLES ?= 10
DATASET ?= GunPoint

.PHONY: install test quick dataset full analyze

install:  ## Install the pinned environment (Python 3.13 was used)
	$(PYTHON) -m pip install -r requirements.txt

test:  ## Check that aeon's InterpolationImputer matches pyts
	$(PYTHON) -m pytest -q tests

quick:  ## A few minutes: 2 datasets, 2 resamples, 2 rates, 2 classifiers
	$(PYTHON) benchmark.py --datasets GunPoint ItalyPowerDemand --resamples 2 \
		--rates 0.2 0.5 --classifiers 1nn-euclidean minirocket --no-real-missing \
		--results-dir results-quick
	$(PYTHON) analyze.py --results-dir results-quick --output-dir report-quick

dataset:  ## One dataset with the default settings, e.g. make dataset DATASET=Coffee
	$(PYTHON) benchmark.py --datasets $(DATASET) --no-real-missing \
		--resamples $(RESAMPLES) --n-jobs $(N_JOBS)

full:  ## The full benchmark (hours); an interrupted run resumes
	$(PYTHON) benchmark.py --resamples $(RESAMPLES) --n-jobs $(N_JOBS)

analyze:  ## Report from the results in results/ (seconds)
	$(PYTHON) analyze.py --results-dir results --output-dir report --cd-rates 0.2 0.4
