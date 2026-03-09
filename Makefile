.PHONY: compile-generator run-experiments clean

compile-generator:
	mkdir -p bin
	javac -d bin src/ReferenciaGenerator.java

run-experiments: compile-generator
	.venv/bin/python scripts/run_experiments.py

clean:
	rm -rf bin
