import csv
import gzip


def pregunta_06():
    """
    La quinta columna (`metrics`) contiene pares `clave:valor` separados por
    comas. Para cada clave, encuentre el valor mínimo y el valor máximo que
    aparecen en todo el archivo. Retorne una lista de tuplas
    `(clave, mínimo, máximo)` ordenada alfabéticamente por la clave.

    Observe que el orden es mínimo y luego máximo, al contrario de la
    pregunta 5.

    Ejemplo del formato de la respuesta:

        [("aaa", 1, 9), ("bbb", 1, 9), ...]
    """

    datos = []
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as archivo:
        lector = csv.reader(archivo, delimiter="\t")
        for fila in lector:
            datos.append(fila)

    minimos = {}
    maximos = {}
    for fila in datos:
        pares = fila[4].split(",")
        for par in pares:
            partes = par.split(":")
            clave = partes[0]
            valor = int(partes[1])
            if clave in maximos:
                if valor > maximos[clave]:
                    maximos[clave] = valor
                if valor < minimos[clave]:
                    minimos[clave] = valor
            else:
                maximos[clave] = valor
                minimos[clave] = valor

    resultado = []
    for clave in sorted(maximos):
        resultado.append((clave, minimos[clave], maximos[clave]))

    return resultado
