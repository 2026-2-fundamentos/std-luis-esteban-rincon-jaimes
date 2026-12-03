import csv
import gzip


def pregunta_04():
    """
    Cuente cuántos registros hay en cada mes, usando la fecha de la tercera
    columna (`date`). Represente el mes como un texto de dos dígitos y retorne
    una lista de tuplas `(mes, cantidad)` ordenada por el mes.

    Ejemplo del formato de la respuesta:

        [("01", 3), ("02", 4), ("03", 2), ...]
    """

    datos = []
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as archivo:
        lector = csv.reader(archivo, delimiter="\t")
        for fila in lector:
            datos.append(fila)

    cantidades = {}
    for fila in datos:
        fecha = fila[2]
        mes = fecha[5:7]
        if mes in cantidades:
            cantidades[mes] = cantidades[mes] + 1
        else:
            cantidades[mes] = 1

    resultado = []
    for mes in sorted(cantidades):
        resultado.append((mes, cantidades[mes]))

    return resultado
