import json

import pandas as pd


def main():
    """
    Antes de limpiar o analizar un conjunto de datos, un analista debe
    documentar qué problemas tiene. En este laboratorio usted no va a limpiar
    `data/ventas.csv.gz`: va a construir un reporte de calidad que deje evidencia
    de sus problemas, tal como están en el archivo.

    Lea `data/ventas.csv.gz` sin modificar sus valores. Para trabajar con los
    encabezados, normalícelos: páselos a minúsculas, elimine los espacios al
    inicio y al final (y cualquier marca BOM) y reemplace los espacios
    internos por `_`. Las columnas requeridas son `supplier_id`, `supplier`,
    `country`, `city`, `purchase_date`, `amount`, `discount`, `weight`,
    `units`, `unit_price` y `contact_email`.

    Escriba el reporte en `submission/data_quality_report.json` con estas
    claves:

    - `row_count`: cantidad de filas de datos.
    - `column_count`: cantidad de columnas.
    - `missing_required_columns`: lista ordenada de columnas requeridas que no
      están en el archivo.
    - `unexpected_columns`: lista ordenada de columnas del archivo que no son
      requeridas.
    - `duplicate_row_count`: cantidad de filas idénticas a una fila anterior.
    - `duplicate_supplier_id_row_count`: cantidad de filas cuyo `supplier_id`
      aparece más de una vez (cuente todas esas filas, no solo las
      repetidas).
    - `missing_value_count_by_column`: diccionario con la cantidad de valores
      faltantes de cada columna. Considere faltantes las celdas vacías y las
      que contienen `N/A`.
    - `invalid_email_count`: cantidad de valores de `contact_email` que no
      tienen la forma `usuario@dominio.extension`.
    - `invalid_unit_count`: cantidad de valores numéricos de `units` que no son
      enteros positivos. Los valores faltantes no se cuentan aquí.
    - `country_values`: lista ordenada de los valores distintos de `country`,
      escritos exactamente como aparecen en el archivo.

    La función también debe retornar el reporte como un diccionario.

    Ejemplo del formato del reporte:

        {
          "row_count": 103,
          "column_count": 11,
          "missing_required_columns": [],
          ...
          "country_values": [" Colombia ", "CO", ...]
        }
    """

    data = pd.read_csv("data/ventas.csv.gz", dtype=str, keep_default_na=False)

    nuevas_columnas = []
    for columna in data.columns:
        nombre = columna.lower().replace("\ufeff", "").strip()
        nombre = nombre.replace(" ", "_")
        nuevas_columnas.append(nombre)
    data.columns = nuevas_columnas

    requeridas = [
        "supplier_id",
        "supplier",
        "country",
        "city",
        "purchase_date",
        "amount",
        "discount",
        "weight",
        "units",
        "unit_price",
        "contact_email",
    ]

    columnas = list(data.columns)

    faltantes = []
    for columna in requeridas:
        if columna not in columnas:
            faltantes.append(columna)
    faltantes.sort()

    inesperadas = []
    for columna in columnas:
        if columna not in requeridas:
            inesperadas.append(columna)
    inesperadas.sort()

    faltantes_por_columna = {}
    for columna in requeridas:
        cantidad = 0
        for valor in data[columna]:
            if valor == "" or valor == "N/A":
                cantidad = cantidad + 1
        faltantes_por_columna[columna] = cantidad

    correos_invalidos = 0
    for correo in data["contact_email"]:
        partes = correo.split("@")
        if len(partes) != 2:
            correos_invalidos = correos_invalidos + 1
        else:
            usuario = partes[0]
            dominio = partes[1]
            if usuario == "" or "." not in dominio:
                correos_invalidos = correos_invalidos + 1

    unidades_invalidas = 0
    for unidad in data["units"]:
        if unidad == "" or unidad == "N/A":
            continue
        if not unidad.isdigit():
            unidades_invalidas = unidades_invalidas + 1
        elif int(unidad) <= 0:
            unidades_invalidas = unidades_invalidas + 1

    reporte = {
        "row_count": len(data),
        "column_count": len(data.columns),
        "missing_required_columns": faltantes,
        "unexpected_columns": inesperadas,
        "duplicate_row_count": int(data.duplicated().sum()),
        "duplicate_supplier_id_row_count": int(
            data["supplier_id"].duplicated(keep=False).sum()
        ),
        "missing_value_count_by_column": faltantes_por_columna,
        "invalid_email_count": correos_invalidos,
        "invalid_unit_count": unidades_invalidas,
        "country_values": sorted(data["country"].unique().tolist()),
    }

    with open("submission/data_quality_report.json", "w", encoding="utf-8") as archivo:
        json.dump(reporte, archivo, ensure_ascii=False, indent=2)

    return reporte
