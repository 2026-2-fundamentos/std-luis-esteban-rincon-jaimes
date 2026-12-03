import glob

import pandas as pd


def limpiar_trabajo(valor):
    valor = valor.replace(".", "")
    valor = valor.replace("-", "_")
    return valor


def limpiar_educacion(valor):
    valor = valor.replace(".", "_")
    if valor == "unknown":
        return None
    return valor


def convertir_binario(valor, positivo):
    if valor == positivo:
        return 1
    return 0


def clean_campaign_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Los datos de una campaña de mercadeo bancario llegaron repartidos en diez
    archivos comprimidos, `data/bank-marketing-campaing-*.csv.gz`, con
    información mezclada del cliente, de la campaña y del contexto económico.
    Su tarea es leerlos directamente desde los archivos comprimidos, sin
    descomprimirlos a mano, y separarlos en tres tablas limpias.

    Guarde cada tabla como un CSV sin comprimir en `submission/`, sin el índice
    de Pandas y con las columnas en el orden indicado:

    1. `client.csv`: `client_id`, `age`, `job`, `marital`, `education`,
       `credit_default` y `mortgage`.
       - En `job`, elimine los puntos y cambie los guiones por guiones bajos.
       - En `education`, cambie los puntos por guiones bajos y deje el valor
         `unknown` como faltante.
       - En `credit_default` y `mortgage`, escriba 1 si el valor es `yes` y 0
         en cualquier otro caso.

    2. `campaign.csv`: `client_id`, `number_contacts`, `contact_duration`,
       `previous_campaign_contacts`, `previous_outcome`, `campaign_outcome` y
       `last_contact_date`.
       - En `previous_outcome`, escriba 1 si el valor es `success` y 0 en
         cualquier otro caso.
       - En `campaign_outcome`, escriba 1 si el valor es `yes` y 0 en
         cualquier otro caso.
       - Construya `last_contact_date` a partir de las columnas `month` y
         `day`, usando el año 2022 y el formato `AAAA-MM-DD`.

    3. `economics.csv`: `client_id`, `cons_price_idx` y
       `euribor_three_months`.

    La función también debe retornar las tres tablas, en el orden `client`,
    `campaign` y `economics`.

    Ejemplo del formato de `campaign.csv`:

        client_id,number_contacts,contact_duration,...,last_contact_date
        0,1,261,...,2022-05-13
        ...
    """

    archivos = sorted(glob.glob("data/bank-marketing-campaing-*.csv.gz"))

    partes = []
    for archivo in archivos:
        tabla = pd.read_csv(archivo)
        partes.append(tabla)

    datos = pd.concat(partes, ignore_index=True)

    client = datos[
        [
            "client_id",
            "age",
            "job",
            "marital",
            "education",
            "credit_default",
            "mortgage",
        ]
    ].copy()

    client["job"] = client["job"].apply(limpiar_trabajo)
    client["education"] = client["education"].apply(limpiar_educacion)
    client["credit_default"] = client["credit_default"].apply(
        lambda valor: convertir_binario(valor, "yes")
    )
    client["mortgage"] = client["mortgage"].apply(
        lambda valor: convertir_binario(valor, "yes")
    )

    campaign = datos[
        [
            "client_id",
            "number_contacts",
            "contact_duration",
            "previous_campaign_contacts",
            "previous_outcome",
            "campaign_outcome",
            "month",
            "day",
        ]
    ].copy()

    meses = {
        "mar": "03",
        "apr": "04",
        "may": "05",
        "jun": "06",
        "jul": "07",
        "aug": "08",
        "sep": "09",
        "oct": "10",
        "nov": "11",
        "dec": "12",
    }

    campaign["previous_outcome"] = campaign["previous_outcome"].apply(
        lambda valor: convertir_binario(valor, "success")
    )
    campaign["campaign_outcome"] = campaign["campaign_outcome"].apply(
        lambda valor: convertir_binario(valor, "yes")
    )

    meses_texto = campaign["month"].tolist()
    dias = campaign["day"].tolist()

    fechas = []
    for i in range(len(campaign)):
        numero_mes = meses[meses_texto[i]]
        dia = int(dias[i])
        dia_texto = str(dia)
        if dia < 10:
            dia_texto = "0" + dia_texto

        fechas.append("2022-" + numero_mes + "-" + dia_texto)

    campaign["last_contact_date"] = fechas
    campaign = campaign[
        [
            "client_id",
            "number_contacts",
            "contact_duration",
            "previous_campaign_contacts",
            "previous_outcome",
            "campaign_outcome",
            "last_contact_date",
        ]
    ]

    economics = datos[
        [
            "client_id",
            "cons_price_idx",
            "euribor_three_months",
        ]
    ].copy()

    client.to_csv("submission/client.csv", index=False)
    campaign.to_csv("submission/campaign.csv", index=False)
    economics.to_csv("submission/economics.csv", index=False)

    return client, campaign, economics
