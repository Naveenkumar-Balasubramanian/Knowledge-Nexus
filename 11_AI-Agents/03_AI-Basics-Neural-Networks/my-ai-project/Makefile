# Makefile - short names for each step (Linux / Mac / WSL). On Windows use: python run.py <step>
PY ?= python3

.PHONY: data train eval predict all test clean
data:            ## download (simulate), clean and split
	$(PY) run.py data
train: data      ## train the model
	$(PY) run.py train
eval: train      ## evaluate on the test split
	$(PY) run.py evaluate
predict:         ## one prediction with example values
	$(PY) run.py predict --engine_temp_c 118 --oil_pressure_bar 1.8 --vibration_g 2.4
all:
	$(PY) run.py all
test:            ## run the unit tests
	$(PY) -m pytest -q
clean:           ## delete generated data, models and reports
	rm -f data/raw/*.csv data/interim/*.csv data/processed/*.csv models/*.npz reports/*.csv reports/*.json reports/figures/*.png
