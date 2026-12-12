.PHONY: setup data run test
setup:
	python -m pip install -r requirements.txt
data: data/raw/cookie_cats.csv

data/raw/cookie_cats.csv:
	mkdir -p data/raw
	curl -fLSs https://www.kaggle.com/api/v1/datasets/download/yufengsui/mobile-games-ab-testing -o data/raw/cookie-cats.zip
	unzip -o data/raw/cookie-cats.zip cookie_cats.csv -d data/raw

run: data
	python -m src.run
test:
	python -m pytest -q
