import csv
import gzip


def pregunta_08():
    """
    Repita la pregunta 7, pero ahora cada lista de letras debe contener cada
    letra una sola vez y estar ordenada alfabéticamente. Retorne una lista de
    tuplas `(valor, letras)` ordenada por el valor.

    Ejemplo del formato de la respuesta:

        [(0, ["C"]), (1, ["B", "E"]), (2, ["A", "E"]), ...]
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
            if letra not in grupos[valor]:
                grupos[valor].append(letra)
        else:
            grupos[valor] = [letra]

    resultado = []
    for valor in sorted(grupos):
        letras = grupos[valor]
        letras.sort()
        resultado.append((valor, letras))

    return resultado
