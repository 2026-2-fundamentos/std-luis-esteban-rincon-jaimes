import csv
import gzip


def pregunta_09():
    """
    Cuente cuántas veces aparece cada clave en la quinta columna (`metrics`)
    de todo el archivo. Retorne un diccionario `{clave: cantidad}` con las
    claves en orden alfabético.

    Ejemplo del formato de la respuesta:

        {"aaa": 13, "bbb": 16, "ccc": 23, ...}
    """

    datos = []
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as archivo:
        lector = csv.reader(archivo, delimiter="\t")
        for fila in lector:
            datos.append(fila)

    cantidades = {}
    for fila in datos:
        pares = fila[4].split(",")
        for par in pares:
            partes = par.split(":")
            clave = partes[0]
            if clave in cantidades:
                cantidades[clave] = cantidades[clave] + 1
            else:
                cantidades[clave] = 1

    resultado = {}
    for clave in sorted(cantidades):
        resultado[clave] = cantidades[clave]

    return resultado
