.PHONY: setup data run test
setup:
	python -m pip install -r requirements.txt
data:
	kaggle datasets download -d yufengsui/mobile-games-ab-testing -p data/raw --unzip
run:
	python -m src.run
test:
	python -m pytest -q
