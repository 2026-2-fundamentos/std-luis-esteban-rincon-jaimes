import datetime

import pandas as pd


def clean_texto(valor):
    valor = valor.lower()
    valor = valor.replace("-", " ")
    valor = " ".join(valor.split())
    return valor


def clean_fecha(valor):
    formatos = ["%d/%m/%Y", "%Y-%m-%d", "%Y/%m/%d"]
    for formato in formatos:
        try:
            fecha = datetime.datetime.strptime(valor, formato)
            return fecha.strftime("%Y-%m-%d")
        except ValueError:
            pass
    return ""


def clean_monto(valor):
    valor = valor.replace("$", "")
    valor = valor.replace(",", "")
    valor = valor.replace(" ", "")
    return int(float(valor))


def clean_estrato(valor):
    return int(float(valor))


def clean_comuna(valor):
    if valor == "":
        return ""
    return str(int(float(valor)))


def pregunta_01():
    """
    El archivo `data/solicitudes_de_credito.csv.gz` contiene las solicitudes de
    un programa de crédito, pero llegó sucio: tiene una columna de índice que
    no pertenece a los datos, registros duplicados, registros incompletos y
    valores que representan lo mismo escritos de formas distintas en los
    campos de texto, las fechas, el estrato y el monto.

    Su tarea es limpiarlo y guardar el resultado en
    `submission/solicitudes_de_credito.csv`, usando punto y coma (`;`) como
    separador y sin el índice de Pandas.

    El archivo limpio debe cumplir lo siguiente:

    - Contiene solamente las nueve columnas `sexo`, `tipo_de_emprendimiento`,
      `idea_negocio`, `barrio`, `estrato`, `comuna_ciudadano`,
      `fecha_de_beneficio`, `monto_del_credito` y `línea_credito`, en ese
      orden.
    - Los campos de texto están en minúsculas y sus palabras separadas por
      espacios.
    - `estrato` y `monto_del_credito` son números enteros, sin símbolos ni
      separadores de miles.
    - Todas las fechas de `fecha_de_beneficio` usan un mismo formato, por
      ejemplo `AAAA-MM-DD`.
    - No hay registros incompletos. La única excepción es
      `comuna_ciudadano`: sus valores faltantes son parte de los datos
      originales y deben conservarse.
    - No hay registros duplicados.

    Ejemplo del formato del archivo:

        sexo;tipo_de_emprendimiento;idea_negocio;barrio;estrato;...
        femenino;comercio;almacen de ropa en;los cerros el vergel;2;...
        ...
    """

    tabla = pd.read_csv(
        "data/solicitudes_de_credito.csv.gz",
        sep=";",
        dtype=str,
        keep_default_na=False,
    )

    tabla = tabla.drop(columns=[tabla.columns[0]])

    tabla.columns = [
        "sexo",
        "tipo_de_emprendimiento",
        "idea_negocio",
        "barrio",
        "estrato",
        "comuna_ciudadano",
        "fecha_de_beneficio",
        "monto_del_credito",
        "línea_credito",
    ]

    columnas_texto = [
        "sexo",
        "tipo_de_emprendimiento",
        "idea_negocio",
        "barrio",
        "línea_credito",
    ]
    for columna in columnas_texto:
        tabla[columna] = tabla[columna].apply(clean_texto)

    tabla["fecha_de_beneficio"] = tabla["fecha_de_beneficio"].apply(clean_fecha)
    tabla["estrato"] = tabla["estrato"].apply(clean_estrato)
    tabla["monto_del_credito"] = tabla["monto_del_credito"].apply(clean_monto)
    tabla["comuna_ciudadano"] = tabla["comuna_ciudadano"].apply(clean_comuna)

    filas_completas = []
    for i in range(len(tabla)):
        completa = True
        for columna in tabla.columns:
            if columna == "comuna_ciudadano":
                continue
            if tabla.loc[i, columna] == "":
                completa = False
        filas_completas.append(completa)

    tabla = tabla[filas_completas]
    tabla = tabla.drop_duplicates()

    tabla.to_csv(
        "submission/solicitudes_de_credito.csv",
        sep=";",
        index=False,
    )
