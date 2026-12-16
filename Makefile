.PHONY: install test lint demo clean

install:
	python3 -m pip install -r requirements.txt

test:
	python3 -m pytest -v

lint:
	python3 -m flake8 --max-line-length=80 src tests

demo:
	./run.sh asm -i examples/vector_abs_1.yaml -o out.bin --test
	./run.sh vm -i out.bin -d dump.csv -r 1000:1010
	cat dump.csv

clean:
	rm -rf .pytest_cache out.bin dump.csv
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
