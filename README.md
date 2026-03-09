# Caso 2 - Memoria Virtual (ISIS2203)

Este proyecto incluye:
- Generador de referencias de direcciones virtuales para multiplicacion de matrices (Actividad 1).
- Automatizacion de 81 escenarios con el simulador entregado (Actividad 2).
- Graficas y analisis cuantitativo de desempeno (Actividad 3).
- Informe en LaTeX (`report/informe.tex`).

## Estructura
- `src/ReferenciaGenerator.java`: programa Java para generar el archivo de referencias.
- `scripts/run_experiments.py`: corre 81 escenarios y genera csv/xlsx/graficas.
- `data/referencias/`: archivos de referencias generados.
- `data/resultados/`: resultados tabulares y graficas.
- `report/informe.tex`: informe final.

## Requisitos
- Java 17 (compilar generador)
- Java 21 (ejecutar `Simulador/simulador.jar`)
- Python 3 + venv

## Uso rapido
1. Crear entorno Python:
```bash
python3 -m venv .venv
.venv/bin/pip install pandas matplotlib openpyxl
```

2. Compilar generador:
```bash
mkdir -p bin
javac -d bin src/ReferenciaGenerator.java
```

3. Generar un archivo de referencias (ejemplo 8x8, TP=64):
```bash
java -cp bin ReferenciaGenerator 8 8 8 8 64 data/referencias/refs_8x8_tp64.txt
```

4. Correr los 81 escenarios y generar resultados:
```bash
.venv/bin/python scripts/run_experiments.py
```

5. Compilar informe LaTeX:
```bash
cd report
pdflatex informe.tex
pdflatex informe.tex
```

## Salidas principales
- `data/resultados/resultados_81_escenarios.xlsx`
- `data/resultados/resultados_81_escenarios.csv`
- `data/resultados/graficas/fallas/*.png` (9 graficas)
- `data/resultados/graficas/tiempo/*.png` (9 graficas)
