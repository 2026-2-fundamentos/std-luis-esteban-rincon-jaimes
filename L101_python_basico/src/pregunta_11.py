import csv
import gzip


def pregunta_11():
    """
    La cuarta columna (`codes`) contiene letras minúsculas separadas por
    comas. Para cada una de esas letras, sume los valores de la segunda
    columna (`value`) de los registros en los que aparece. Retorne un
    diccionario `{letra: suma}` con las letras en orden alfabético.

    Ejemplo del formato de la respuesta:

        {"a": 122, "b": 49, "c": 91, ...}
    """

    datos = []
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as archivo:
        lector = csv.reader(archivo, delimiter="\t")
        for fila in lector:
            datos.append(fila)

    sumas = {}
    for fila in datos:
        valor = int(fila[1])
        letras = fila[3].split(",")
        for letra in letras:
            if letra in sumas:
                sumas[letra] = sumas[letra] + valor
            else:
                sumas[letra] = valor

    resultado = {}
    for letra in sorted(sumas):
        resultado[letra] = sumas[letra]

    return resultado
