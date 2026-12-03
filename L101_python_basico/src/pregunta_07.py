import csv
import gzip


def pregunta_07():
    """
    Para cada valor distinto de la segunda columna (`value`), construya la
    lista de letras de la primera columna (`letter`) que aparecen con ese
    valor. Conserve las letras repetidas y el orden en que aparecen en el
    archivo. Retorne una lista de tuplas `(valor, letras)` ordenada por el
    valor.

    Ejemplo del formato de la respuesta:

        [(0, ["C"]), (1, ["E", "B", "E"]), (2, ["A", "E"]), ...]
    """

    datos = []
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as archivo:
        lector = csv.reader(archivo, delimiter="\t")
        for fila in lector:
            datos.append(fila)

    grupos = {}
    for fila in datos:
        letra = fila[0]
        valor = int(fila[1])
        if valor in grupos:
            grupos[valor].append(letra)
        else:
            grupos[valor] = [letra]

    resultado = []
    for valor in sorted(grupos):
        resultado.append((valor, grupos[valor]))

    return resultado
