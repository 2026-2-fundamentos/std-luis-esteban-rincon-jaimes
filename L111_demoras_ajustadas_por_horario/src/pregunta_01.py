import pandas as pd


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Una autoridad aeronáutica publica cada año un ranking de aerolíneas según
    su tasa de demora, y algunas aerolíneas se quejan de que es injusto: las
    demoras se acumulan a lo largo del día, de modo que una aerolínea con
    muchos vuelos en la tarde y la noche parece peor aunque opere igual de
    bien que las demás. Su tarea es construir un ranking que tenga en cuenta
    la mezcla de horarios de cada aerolínea.

    El archivo `data/flights_by_carrier_day_hour.csv.gz` tiene los vuelos
    nacionales entre 2006 y 2008, agregados por año, mes, día de la semana,
    hora programada de salida (`scheduled_departure_hour`) y aerolínea
    (`reporting_airline`). Use las columnas `operated_flights` (vuelos
    operados) y `delayed_departure_15_flights` (vuelos que salieron con 15
    minutos o más de demora).

    Siga estos pasos:

    1. Calcule la tasa nacional de demora de cada hora programada de salida:
       vuelos demorados sobre vuelos operados, con todas las aerolíneas
       juntas.
    2. Para cada aerolínea, calcule las demoras esperadas: en cada hora,
       multiplique sus vuelos operados por la tasa nacional de esa hora, y
       sume sobre todas las horas. Son las demoras que tendría si en cada hora
       se comportara como el promedio nacional.
    3. Divida las demoras observadas entre las esperadas. Un valor mayor que 1
       significa que la aerolínea se demora más de lo que explican sus
       horarios.

    Genere dos archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `hourly_delay_rates.csv`, con una fila por hora, de 0 a 23:
       `scheduled_departure_hour`, `operated_flights`,
       `delayed_departure_15_flights` y `delay_rate`.

    2. `carrier_adjusted_delays.csv`, con una fila por aerolínea:
       `reporting_airline`, `operated_flights`,
       `delayed_departure_15_flights`, `delay_rate` (la tasa sin ajustar),
       `expected_delayed_flights`, `observed_to_expected_ratio`, `crude_rank`
       y `adjusted_rank`. Incluya solamente aerolíneas con al menos 100 000
       vuelos operados. `crude_rank` es la posición según `delay_rate` y
       `adjusted_rank` la posición según `observed_to_expected_ratio`; en
       ambos, 1 es la peor aerolínea. Ordene la tabla por `adjusted_rank`.

    Compare los dos rankings: las aerolíneas que cambian de posición son las
    que el ranking sin ajustar juzga mal por sus horarios.

    La función también debe retornar las dos tablas, en el mismo orden.

    Ejemplo del formato de `carrier_adjusted_delays.csv`:

        reporting_airline,operated_flights,...,crude_rank,adjusted_rank
        EV,819223,...,1,1
        ...
    """

    vuelos = pd.read_csv("data/flights_by_carrier_day_hour.csv.gz")

    tasas = vuelos.groupby("scheduled_departure_hour")[
        ["operated_flights", "delayed_departure_15_flights"]
    ].sum()

    tasas["delay_rate"] = (
        tasas["delayed_departure_15_flights"] / tasas["operated_flights"]
    )

    hourly = tasas.reset_index()
    hourly = hourly[
        [
            "scheduled_departure_hour",
            "operated_flights",
            "delayed_departure_15_flights",
            "delay_rate",
        ]
    ]

    datos = vuelos.merge(
        tasas[["delay_rate"]],
        left_on="scheduled_departure_hour",
        right_index=True,
        how="left",
    )

    datos["expected"] = datos["operated_flights"] * datos["delay_rate"]

    aerolinas = datos.groupby("reporting_airline")[
        ["operated_flights", "delayed_departure_15_flights", "expected"]
    ].sum()
    aerolinas = aerolinas.reset_index()
    aerolinas = aerolinas.rename(
        columns={"expected": "expected_delayed_flights"}
    )

    aerolinas["delay_rate"] = (
        aerolinas["delayed_departure_15_flights"] / aerolinas["operated_flights"]
    )
    aerolinas["observed_to_expected_ratio"] = (
        aerolinas["delayed_departure_15_flights"]
        / aerolinas["expected_delayed_flights"]
    )

    aerolinas = aerolinas[aerolinas["operated_flights"] >= 100000].copy()

    aerolinas["crude_rank"] = aerolinas["delay_rate"].rank(
        ascending=False, method="first"
    )
    aerolinas["adjusted_rank"] = aerolinas["observed_to_expected_ratio"].rank(
        ascending=False, method="first"
    )
    aerolinas["crude_rank"] = aerolinas["crude_rank"].astype(int)
    aerolinas["adjusted_rank"] = aerolinas["adjusted_rank"].astype(int)

    aerolinas = aerolinas.sort_values("adjusted_rank")
    aerolinas = aerolinas[
        [
            "reporting_airline",
            "operated_flights",
            "delayed_departure_15_flights",
            "delay_rate",
            "expected_delayed_flights",
            "observed_to_expected_ratio",
            "crude_rank",
            "adjusted_rank",
        ]
    ]

    hourly.to_csv("submission/hourly_delay_rates.csv", index=False)
    aerolinas.to_csv("submission/carrier_adjusted_delays.csv", index=False)

    return hourly, aerolinas
