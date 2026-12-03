import json

import pandas as pd


def grupo_edad(edad):
    if edad < 30:
        return "18-29"
    if edad < 40:
        return "30-39"
    if edad < 50:
        return "40-49"
    return "50-64"


def grupo_bmi(bmi):
    if bmi < 18.5:
        return "bajo peso"
    if bmi < 25:
        return "normal"
    if bmi < 30:
        return "sobrepeso"
    return "obesidad"


def grupo_hijos(hijos):
    if hijos == 0:
        return "0"
    if hijos <= 2:
        return "1-2"
    return "3+"


def crear_clave(fila, columnas):
    partes = []
    for columna in columnas:
        partes.append(str(fila[columna]))
    return "|".join(partes)


def evaluar_esquema(datos, columnas):
    tabla = datos.copy()
    tabla["clave"] = tabla.apply(
        lambda fila: crear_clave(fila, columnas), axis=1
    )

    conteos = tabla["clave"].value_counts()
    claves_publicadas = conteos[conteos >= 5].index
    publicados = tabla[tabla["clave"].isin(claves_publicadas)].copy()

    clases_sin_diversidad = []
    for clave in publicados["clave"].unique():
        grupo = publicados[publicados["clave"] == clave]
        if len(grupo["smoker"].unique()) == 1:
            clases_sin_diversidad.append(clave)

    registros_sin_diversidad = publicados[
        publicados["clave"].isin(clases_sin_diversidad)
    ]

    resultado = {
        "quasi_identifiers": columnas,
        "equivalence_classes": int(len(conteos)),
        "k_before_suppression": int(conteos.min()),
        "suppressed_records": int(conteos[conteos < 5].sum()),
        "published_records": int(len(publicados)),
        "published_classes": int(len(claves_publicadas)),
        "classes_without_smoker_diversity": int(len(clases_sin_diversidad)),
        "records_without_smoker_diversity": int(len(registros_sin_diversidad)),
    }

    return resultado, publicados


def pregunta_01():
    """
    Una aseguradora quiere publicar datos de sus afiliados para que un grupo
    de investigación estudie el costo de los seguros, sin que nadie pueda
    reconocer a una persona. El archivo `data/insurance.csv.gz` tiene una fila
    por afiliado con su edad (`age`), sexo (`sex`), índice de masa corporal
    (`bmi`), número de hijos (`children`), si fuma (`smoker`), región
    (`region`) y el costo de su seguro (`charges`).

    El archivo no tiene nombres ni documentos, pero eso no basta: la edad, el
    sexo, el índice de masa corporal, el número de hijos y la región son
    cuasi-identificadores, porque combinados pueden señalar a una persona.
    `smoker` es el atributo sensible que se quiere proteger.

    En este laboratorio usted va a medir el riesgo de reidentificación y a
    decidir qué publicar. Use estas definiciones:

    - Una clase de equivalencia es un grupo de registros con los mismos
      valores en todos los cuasi-identificadores. Un conjunto de datos cumple
      k-anonimato si toda clase tiene al menos k registros. Use k = 5.
    - `age_group`: `18-29`, `30-39`, `40-49` o `50-64`.
    - `bmi_group`: `bajo peso` (menos de 18.5), `normal` (desde 18.5 y menos
      de 25), `sobrepeso` (desde 25 y menos de 30) u `obesidad` (30 o más).
    - `children_group`: `0`, `1-2` o `3+`.

    Evalúe dos esquemas de generalización:

    - `with_children`: `age_group`, `sex`, `bmi_group`, `children_group` y
      `region`.
    - `without_children`: `age_group`, `sex`, `bmi_group` y `region`; el
      número de hijos no se publica.

    En cada esquema, suprima (no publique) los registros de las clases con
    menos de 5 registros. Luego, entre las clases publicadas, identifique las
    que no tienen diversidad en el atributo sensible, es decir, aquellas en
    las que todos los afiliados fuman o ninguno fuma: en esas clases, saber
    que alguien pertenece a ellas revela si fuma.

    Escriba `submission/privacy_report.json` con estas claves:

    - `original_k`: el menor tamaño de clase usando los cuasi-identificadores
      originales, sin generalizar.
    - `original_unique_records`: cuántos registros son los únicos de su clase
      con los cuasi-identificadores originales.
    - `schemes`: un diccionario con una entrada por esquema (`with_children` y
      `without_children`), cada una con las claves `quasi_identifiers` (la
      lista de columnas del esquema), `equivalence_classes` (clases antes de
      suprimir), `k_before_suppression`, `suppressed_records`,
      `published_records`, `published_classes`,
      `classes_without_smoker_diversity` y
      `records_without_smoker_diversity`.
    - `selected_scheme`: el esquema que suprime menos registros.
    - `mean_charges_original` y `mean_charges_published`: el costo promedio
      de todos los afiliados y el de los registros publicados con el esquema
      seleccionado.
    - `smoker_rate_original` y `smoker_rate_published`: la proporción de
      fumadores en ambos casos.

    Escriba también `submission/insurance_published.csv`, sin el índice de
    Pandas, con los registros publicados del esquema seleccionado, en el
    mismo orden del archivo original, y las columnas del esquema seguidas de
    `smoker` y `charges`.

    La función también debe retornar el reporte como un diccionario.

    Ejemplo del formato del reporte:

        {
          "original_k": 1,
          "original_unique_records": 1330,
          "schemes": {
            "with_children": {
              "quasi_identifiers": ["age_group", "sex", ...],
              "equivalence_classes": 278,
              ...
            },
            ...
          },
          ...
        }
    """

    datos = pd.read_csv("data/insurance.csv.gz")

    datos["age_group"] = datos["age"].apply(grupo_edad)
    datos["bmi_group"] = datos["bmi"].apply(grupo_bmi)
    datos["children_group"] = datos["children"].apply(grupo_hijos)

    columnas_originales = ["age", "sex", "bmi", "children", "region"]
    original = datos.copy()
    original["clave"] = original.apply(
        lambda fila: crear_clave(fila, columnas_originales), axis=1
    )

    conteos_originales = original["clave"].value_counts()
    original_k = int(conteos_originales.min())
    original_unique_records = int(
        conteos_originales[conteos_originales == 1].sum()
    )

    with_children, publicados_con_hijos = evaluar_esquema(
        datos,
        ["age_group", "sex", "bmi_group", "children_group", "region"],
    )
    without_children, publicados_sin_hijos = evaluar_esquema(
        datos,
        ["age_group", "sex", "bmi_group", "region"],
    )

    esquemas = {
        "with_children": with_children,
        "without_children": without_children,
    }

    if (
        with_children["suppressed_records"]
        <= without_children["suppressed_records"]
    ):
        selected_scheme = "with_children"
        publicados = publicados_con_hijos
    else:
        selected_scheme = "without_children"
        publicados = publicados_sin_hijos

    reporte = {
        "original_k": original_k,
        "original_unique_records": original_unique_records,
        "schemes": esquemas,
        "selected_scheme": selected_scheme,
        "mean_charges_original": float(datos["charges"].mean()),
        "mean_charges_published": float(publicados["charges"].mean()),
        "smoker_rate_original": float((datos["smoker"] == "yes").mean()),
        "smoker_rate_published": float((publicados["smoker"] == "yes").mean()),
    }

    with open("submission/privacy_report.json", "w", encoding="utf-8") as archivo:
        json.dump(reporte, archivo, ensure_ascii=False, indent=2)

    columnas_publicadas = esquemas[selected_scheme]["quasi_identifiers"]
    columnas_publicadas = columnas_publicadas + ["smoker", "charges"]
    publicados[columnas_publicadas].to_csv(
        "submission/insurance_published.csv", index=False
    )

    return reporte
