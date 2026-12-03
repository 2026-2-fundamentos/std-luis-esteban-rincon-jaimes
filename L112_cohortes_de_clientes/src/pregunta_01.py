import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd


def build_cohort_analysis() -> pd.DataFrame:
    """
    Una tienda quiere saber si sus clientes vuelven a comprar después de su
    primera compra. Para responder, agrupe a los clientes en cohortes según
    el mes de su primera compra y mida, mes a mes, qué proporción de cada
    cohorte vuelve a comprar. Use `data/sales.csv.gz`, que tiene una fila por
    orden con su cliente (`CustomerID`) y su fecha (`OrderDate`).

    Use estas definiciones:

    - `cohort_month`: el mes de la primera compra del cliente, escrito como
      `AAAA-MM`.
    - `period_index`: los meses transcurridos desde `cohort_month`; es 0 en el
      mes de la primera compra, 1 en el mes siguiente, y así sucesivamente.
    - `active_customers`: la cantidad de clientes distintos de la cohorte que
      compraron en ese período.
    - `cohort_size`: la cantidad de clientes de la cohorte, es decir, sus
      clientes activos en el período 0.
    - `retention_rate`: `active_customers` sobre `cohort_size`.

    Genere dos archivos en `submission/`:

    1. `cohort_retention.csv`, sin el índice de Pandas, con las columnas
       `cohort_month`, `period_index`, `active_customers`, `cohort_size` y
       `retention_rate`, y una fila por cada combinación cohorte–período
       observada, ordenadas por cohorte y período.

    2. `cohort_retention_heatmap.png`, un mapa de calor de `retention_rate`
       con una fila por cohorte (eje vertical) y una columna por período
       (eje horizontal). Muestre los valores como porcentajes. Los períodos
       que todavía no se pueden observar para una cohorte no significan
       retención cero: déjelos vacíos en el mapa.

    La función también debe retornar la tabla de retención.

    Ejemplo del formato de `cohort_retention.csv`:

        cohort_month,period_index,active_customers,cohort_size,retention_rate
        2022-01,0,100,100,1.0
        2022-01,1,26,100,0.26
        ...
    """

    data = pd.read_csv("data/sales.csv.gz")
    data["OrderDate"] = pd.to_datetime(data["OrderDate"])
    data["year"] = data["OrderDate"].dt.year
    data["month"] = data["OrderDate"].dt.month

    primera = data.groupby("CustomerID")["OrderDate"].min().reset_index()
    primera["cohort_year"] = primera["OrderDate"].dt.year
    primera["cohort_month_num"] = primera["OrderDate"].dt.month
    primera["cohort_month"] = primera["OrderDate"].dt.strftime("%Y-%m")

    data = data.merge(
        primera[
            [
                "CustomerID",
                "cohort_year",
                "cohort_month_num",
                "cohort_month",
            ]
        ],
        on="CustomerID",
    )

    data["period_index"] = (
        (data["year"] - data["cohort_year"]) * 12
        + (data["month"] - data["cohort_month_num"])
    )

    activos = (
        data.groupby(["cohort_month", "period_index"])["CustomerID"]
        .nunique()
        .reset_index(name="active_customers")
    )

    tamaños = activos[activos["period_index"] == 0][
        ["cohort_month", "active_customers"]
    ]
    tamaños = tamaños.rename(columns={"active_customers": "cohort_size"})

    retencion = activos.merge(tamaños, on="cohort_month", how="left")
    retencion["retention_rate"] = (retencion["active_customers"] / retencion["cohort_size"])
    retencion = retencion.sort_values(["cohort_month", "period_index"]).reset_index(drop=True)

    retencion = retencion[
        [
            "cohort_month",
            "period_index",
            "active_customers",
            "cohort_size",
            "retention_rate",
        ]
    ]

    retencion.to_csv("submission/cohort_retention.csv", index=False)

    tabla = retencion.pivot(
        index="cohort_month",
        columns="period_index",
        values="retention_rate",
    )

    figura, eje = plt.subplots(figsize=(10, 6))
    mapa = eje.imshow(tabla, cmap="YlGnBu", vmin=0, vmax=1, aspect="auto")

    eje.set_xticks(range(len(tabla.columns)))
    eje.set_xticklabels(tabla.columns)
    eje.set_yticks(range(len(tabla.index)))
    eje.set_yticklabels(tabla.index)
    eje.set_xlabel("Periodo")
    eje.set_ylabel("Cohorte")
    eje.set_title("Retención por cohorte")

    for i in range(len(tabla.index)):
        for j in range(len(tabla.columns)):
            valor = tabla.iloc[i, j]
            if not pd.isna(valor):
                eje.text(j, i, f"{valor:.0%}", ha="center", va="center")

    figura.colorbar(mapa, ax=eje)
    figura.tight_layout()
    figura.savefig("submission/cohort_retention_heatmap.png")
    plt.close(figura)

    return retencion
