import pandas as pd

def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una entidad pública recibe peticiones, quejas, reclamos y sugerencias
    (PQRS) por dos canales, la página web y las cartas, y la ley le da 15 días
    hábiles para responder cada una. Su tarea es medir si la entidad cumple
    ese plazo.

    Los archivos `data/historical_requests_web.csv.gz` y
    `data/historical_requests_letter.csv.gz` tienen una fila por solicitud
    recibida entre 2016 y 2021 por cada canal, con su identificador
    (`record_id`), la fecha de entrada (`in_date`), el día de la semana de
    entrada (`day_name`) y la fecha de respuesta (`out_date`). Si `out_date`
    está vacía, la solicitud todavía no ha sido respondida.

    Tenga en cuenta lo siguiente:

    - Algunas solicitudes aparecen repetidas: elimine las filas idénticas
      dentro de cada canal, para contar cada solicitud una sola vez. Las
      filas sin `record_id` son solicitudes válidas.
    - Llame `letter` al canal de las cartas y `web` al de la página web.
    - Los días hábiles de respuesta son los días de lunes a viernes
      posteriores a la fecha de entrada, hasta la fecha de respuesta
      incluida. Por ejemplo, una solicitud que entra un viernes y se responde
      el lunes siguiente tardó 1 día hábil. No considere los festivos.
    - Los días calendario de respuesta son la diferencia entre la fecha de
      respuesta y la de entrada.
    - Una solicitud cumple el plazo si fue respondida en 15 días hábiles o
      menos. Una solicitud pendiente no ha cumplido el plazo.
    - `on_time_rate` es la proporción de solicitudes que cumplen el plazo,
      sobre el total de solicitudes, incluidas las pendientes.
    - Las medianas de días se calculan solamente con las solicitudes
      respondidas.

    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `channel_summary.csv`, con una fila por canal, en orden alfabético:
       `channel`, `requests`, `answered`, `pending`,
       `median_business_days` y `on_time_rate`.

    2. `yearly_summary.csv`, con una fila por año de entrada y canal,
       ordenada por año y luego por canal: `year`, `channel`, `requests`,
       `pending` y `on_time_rate`.

    3. `entry_day_summary.csv`, con una fila por día de entrada, de lunes a
       domingo, con los dos canales juntos: `day_name`, `requests`,
       `median_calendar_days` y `median_business_days`.

    Observe en el tercer archivo cómo cambia la lectura del tiempo de
    respuesta según se cuenten días calendario o días hábiles.

    La función también debe retornar las tres tablas, en el mismo orden.

    Ejemplo del formato de `channel_summary.csv`:

        channel,requests,answered,pending,median_business_days,on_time_rate
        letter,28138,...
        ...
    """

    web = cargar_canal("data/historical_requests_web.csv.gz", "web")
    letter = cargar_canal("data/historical_requests_letter.csv.gz", "letter")

    datos = pd.concat([web, letter], ignore_index=True)

    datos["answered"] = datos["out_date"].notna()
    datos["pending"] = datos["out_date"].isna()
    datos["year"] = datos["in_date"].dt.year
    datos["calendar_days"] = (datos["out_date"] - datos["in_date"]).dt.days

    dias = []
    for entrada, salida in zip(datos["in_date"], datos["out_date"]):
        if pd.isna(salida):
            dias.append(float("nan"))
        else:
            dias.append(contar_dias_habiles(entrada, salida))

    datos["business_days"] = dias
    datos["on_time"] = datos["business_days"] <= 15

    resumen_canal = (
        datos.groupby("channel")
        .agg(
            requests=("channel", "size"),
            answered=("answered", "sum"),
            pending=("pending", "sum"),
            median_business_days=("business_days", "median"),
            on_time_rate=("on_time", "mean"),
        )
        .reset_index()
        .sort_values("channel")
    )

    resumen_anual = (
        datos.groupby(["year", "channel"])
        .agg(
            requests=("channel", "size"),
            pending=("pending", "sum"),
            on_time_rate=("on_time", "mean"),
        )
        .reset_index()
        .sort_values(["year", "channel"])
    )

    orden_dias = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

    filas = []
    for dia in orden_dias:
        grupo = datos[datos["day_name"] == dia]
        filas.append(
            {
                "day_name": dia,
                "requests": len(grupo),
                "median_calendar_days": grupo["calendar_days"].median(),
                "median_business_days": grupo["business_days"].median(),
            }
        )

    resumen_dias = pd.DataFrame(filas)

    resumen_canal.to_csv("submission/channel_summary.csv", index=False)
    resumen_anual.to_csv("submission/yearly_summary.csv", index=False)
    resumen_dias.to_csv("submission/entry_day_summary.csv", index=False)

    return resumen_canal, resumen_anual, resumen_dias

def contar_dias_habiles(inicio, fin):
    total = 0
    fecha = inicio + pd.Timedelta(days=1)
    while fecha <= fin:
        if fecha.weekday() < 5:
            total = total + 1
        fecha = fecha + pd.Timedelta(days=1)
    return total


def cargar_canal(archivo, canal):
    datos = pd.read_csv(archivo)
    datos = datos.drop_duplicates()
    datos["channel"] = canal
    datos["in_date"] = pd.to_datetime(datos["in_date"])
    datos["out_date"] = pd.to_datetime(datos["out_date"])
    return datos

