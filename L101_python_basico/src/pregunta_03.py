import csv
import gzip


def pregunta_03():
    """
    Sume los valores de la segunda columna (`value`) para cada letra de la
    primera columna (`letter`). Retorne una lista de tuplas `(letra, suma)`
    ordenada alfabéticamente por la letra.

    Ejemplo del formato de la respuesta:

        [("A", 53), ("B", 36), ("C", 27), ...]
    """

    datos = []
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as archivo:
        lector = csv.reader(archivo, delimiter="\t")
        for fila in lector:
            datos.append(fila)

    sumas = {}
    for fila in datos:
        letra = fila[0]
        valor = int(fila[1])
        if letra in sumas:
            sumas[letra] = sumas[letra] + valor
        else:
            sumas[letra] = valor

    resultado = []
    for letra in sorted(sumas):
        resultado.append((letra, sumas[letra]))

    return resultado
