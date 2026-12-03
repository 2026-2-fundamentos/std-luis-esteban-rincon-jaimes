import csv
import gzip


def pregunta_02():
    """
    Cuente cuántos registros hay para cada letra de la primera columna
    (`letter`). Retorne una lista de tuplas `(letra, cantidad)` ordenada
    alfabéticamente por la letra.

    Ejemplo del formato de la respuesta:

        [("A", 8), ("B", 7), ("C", 5), ...]
    """

    datos = []
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as archivo:
        lector = csv.reader(archivo, delimiter="\t")
        for fila in lector:
            datos.append(fila)

    cantidades = {}
    for fila in datos:
        letra = fila[0]
        if letra in cantidades:
            cantidades[letra] = cantidades[letra] + 1
        else:
            cantidades[letra] = 1

    resultado = []
    for letra in sorted(cantidades):
        resultado.append((letra, cantidades[letra]))

    return resultado
