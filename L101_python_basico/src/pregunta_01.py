import csv
import gzip


def pregunta_01():
    """
    Calcule la suma de los valores de la segunda columna (`value`) del
    archivo `data/data.csv.gz` y retorne el resultado como un número entero.

    Ejemplo del formato de la respuesta:

        214
    """

    datos = []
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as archivo:
        lector = csv.reader(archivo, delimiter="\t")
        for fila in lector:
            datos.append(fila)

    suma = 0
    for fila in datos:
        valor = int(fila[1])
        suma = suma + valor

    return suma
