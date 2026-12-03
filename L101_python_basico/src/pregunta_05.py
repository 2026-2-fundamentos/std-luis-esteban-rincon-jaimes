import csv
import gzip


def pregunta_05():
    """
    Para cada letra de la primera columna (`letter`), encuentre el valor
    máximo y el valor mínimo de la segunda columna (`value`). Retorne una lista
    de tuplas `(letra, máximo, mínimo)` ordenada alfabéticamente por la letra.

    Ejemplo del formato de la respuesta:

        [("A", 9, 2), ("B", 9, 1), ...]
    """

    datos = []
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as archivo:
        lector = csv.reader(archivo, delimiter="\t")
        for fila in lector:
            datos.append(fila)

    maximos = {}
    minimos = {}
    for fila in datos:
        letra = fila[0]
        valor = int(fila[1])
        if letra in maximos:
            if valor > maximos[letra]:
                maximos[letra] = valor
            if valor < minimos[letra]:
                minimos[letra] = valor
        else:
            maximos[letra] = valor
            minimos[letra] = valor

    resultado = []
    for letra in sorted(maximos):
        resultado.append((letra, maximos[letra], minimos[letra]))

    return resultado
