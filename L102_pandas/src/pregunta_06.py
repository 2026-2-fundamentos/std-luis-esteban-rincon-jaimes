import pandas as pd


def pregunta_06():
    """
    Usando `data/tbl1.tsv`, obtenga los valores distintos de la columna `c4`,
    conviértalos a mayúsculas y retórnelos como una lista ordenada
    alfabéticamente.

    Ejemplo del formato de la respuesta:

        ["A", "B", "C", "D", "E", "F", "G"]
    """

    data = pd.read_csv("data/tbl1.tsv", sep="\t")
    valores = data["c4"].unique()
    lista = []
    for valor in valores:
        lista.append(valor.upper())
    return sorted(lista)
