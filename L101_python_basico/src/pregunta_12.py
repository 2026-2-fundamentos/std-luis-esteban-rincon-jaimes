import csv
import gzip


def pregunta_12():
    """
    Para cada letra de la primera columna (`letter`), sume todos los valores
    numéricos de los pares `clave:valor` de la quinta columna (`metrics`).
    Retorne un diccionario `{letra: suma}` con las letras en orden alfabético.

    Ejemplo del formato de la respuesta:

        {"A": 177, "B": 187, "C": 114, ...}
    """

    datos = []
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as archivo:
        lector = csv.reader(archivo, delimiter="\t")
        for fila in lector:
            datos.append(fila)

    sumas = {}
    for fila in datos:
        letra = fila[0]
        pares = fila[4].split(",")
        for par in pares:
            partes = par.split(":")
            valor = int(partes[1])
            if letra in sumas:
                sumas[letra] = sumas[letra] + valor
            else:
                sumas[letra] = valor

    resultado = {}
    for letra in sorted(sumas):
        resultado[letra] = sumas[letra]

    return resultado
