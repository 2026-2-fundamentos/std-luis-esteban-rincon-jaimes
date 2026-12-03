import pandas as pd


def banda_descuento(valor):
    if valor == 0:
        return "0%"
    if valor <= 0.05:
        return "1%-5%"
    if valor <= 0.10:
        return "6%-10%"
    return "más de 10%"


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una cadena de suministros de oficina vende mucho, pero la gerencia
    sospecha que parte de esas ventas no deja utilidad. El archivo
    `data/superstore_orders.csv.gz` tiene una fila por línea de pedido, con
    el número de pedido (`Order ID`), las ventas (`Sales`), la utilidad
    (`Profit`), el descuento aplicado (`Discount`, como proporción), el
    segmento del cliente (`Customer Segment`) y la categoría del producto
    (`Product Category`). Una utilidad negativa significa que la línea se
    vendió con pérdida.

    Use estas definiciones:

    - Margen (`profit_margin`): utilidad sobre ventas.
    - Línea con pérdida: una línea cuya utilidad es negativa.
    - `loss_line_rate`: la proporción de líneas con pérdida.
    - `lost_profit`: la suma de las pérdidas de las líneas con pérdida,
      escrita como número positivo.
    - Rango de descuento (`discount_band`): `0%` si no hubo descuento,
      `1%-5%` si fue mayor que 0 y hasta 5 %, `6%-10%` si fue mayor que 5 % y
      hasta 10 %, y `más de 10%` en otro caso.

    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `profitability_summary.csv`, con una sola fila: `lines` (cantidad de
       líneas), `orders` (pedidos distintos), `sales`, `profit`,
       `profit_margin`, `loss_lines` (cantidad de líneas con pérdida),
       `loss_line_rate` y `lost_profit`.

    2. `discount_summary.csv`, con una fila por rango de descuento, en el
       orden en que se definieron arriba: `discount_band`, `lines`, `sales`,
       `profit`, `profit_margin`, `loss_line_rate` y `lost_profit`.

    3. `priority_segments.csv`, con los cinco segmentos segmento–categoría
       que más utilidad pierden: `Customer Segment`, `Product Category`,
       `lines`, `sales`, `profit`, `profit_margin` y `lost_profit`. Considere
       solamente segmentos con al menos 100 líneas y ordénelos por
       `lost_profit` de mayor a menor.

    La función también debe retornar las tres tablas, en el mismo orden.

    Ejemplo del formato de `discount_summary.csv`:

        discount_band,lines,sales,profit,profit_margin,loss_line_rate,...
        0%,166,170539.05,29472.3789,0.1728,0.488,...
        ...
    """

    datos = pd.read_csv(
        "data/superstore_orders.csv.gz",
        sep=";",
        decimal=",",
    )

    datos["discount_band"] = datos["Discount"].apply(banda_descuento)

    perdidas = datos[datos["Profit"] < 0]

    resumen = pd.DataFrame(
        {
            "lines": [len(datos)],
            "orders": [datos["Order ID"].nunique()],
            "sales": [datos["Sales"].sum()],
            "profit": [datos["Profit"].sum()],
            "profit_margin": [datos["Profit"].sum() / datos["Sales"].sum()],
            "loss_lines": [len(perdidas)],
            "loss_line_rate": [len(perdidas) / len(datos)],
            "lost_profit": [-perdidas["Profit"].sum()],
        }
    )

    orden_bandas = ["0%", "1%-5%", "6%-10%", "más de 10%"]

    filas = []
    for nombre in orden_bandas:
        grupo = datos[datos["discount_band"] == nombre]
        grupo_perdidas = grupo[grupo["Profit"] < 0]

        filas.append(
            {
                "discount_band": nombre,
                "lines": len(grupo),
                "sales": grupo["Sales"].sum(),
                "profit": grupo["Profit"].sum(),
                "profit_margin": grupo["Profit"].sum() / grupo["Sales"].sum(),
                "loss_line_rate": len(grupo_perdidas) / len(grupo),
                "lost_profit": -grupo_perdidas["Profit"].sum(),
            }
        )

    descuentos = pd.DataFrame(filas)

    filas = []
    agrupado = datos.groupby(["Customer Segment", "Product Category"])
    for (segmento, categoria), grupo in agrupado:
        if len(grupo) < 100:
            continue

        grupo_perdidas = grupo[grupo["Profit"] < 0]

        filas.append(
            {
                "Customer Segment": segmento,
                "Product Category": categoria,
                "lines": len(grupo),
                "sales": grupo["Sales"].sum(),
                "profit": grupo["Profit"].sum(),
                "profit_margin": grupo["Profit"].sum() / grupo["Sales"].sum(),
                "lost_profit": -grupo_perdidas["Profit"].sum(),
            }
        )

    segmentos = pd.DataFrame(filas)
    segmentos = segmentos.sort_values("lost_profit", ascending=False)
    segmentos = segmentos.head(5)
    segmentos = segmentos[
        [
            "Customer Segment",
            "Product Category",
            "lines",
            "sales",
            "profit",
            "profit_margin",
            "lost_profit",
        ]
    ]

    resumen.to_csv("submission/profitability_summary.csv", index=False)
    descuentos.to_csv("submission/discount_summary.csv", index=False)
    segmentos.to_csv("submission/priority_segments.csv", index=False)

    return resumen, descuentos, segmentos
