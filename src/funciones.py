# funciones que uso en los notebooks del proyecto de Vanguard
# las pongo aqui para no repetir codigo en cada notebook

import pandas as pd
import numpy as np

# orden de los pasos del proceso, lo necesito para saber si alguien va "hacia atras"
ORDEN_PASOS = {"start": 0, "step_1": 1, "step_2": 2, "step_3": 3, "confirm": 4}


def cargar_datos(ruta="../data/raw/"):
    """Carga los 3 datasets y junta las dos partes de la web."""
    demo = pd.read_csv(ruta + "df_final_demo.txt")
    experiment = pd.read_csv(ruta + "df_final_experiment_clients.txt")
    web_1 = pd.read_csv(ruta + "df_final_web_data_pt_1.txt")
    web_2 = pd.read_csv(ruta + "df_final_web_data_pt_2.txt")
    web = pd.concat([web_1, web_2], ignore_index=True)
    return demo, experiment, web


def grupo_edad(edad):
    """Paso la edad a un grupo para poder comparar mejor."""
    if pd.isna(edad):
        return np.nan
    if edad < 30:
        return "18-29"
    elif edad < 40:
        return "30-39"
    elif edad < 50:
        return "40-49"
    elif edad < 60:
        return "50-59"
    else:
        return "60+"


def grupo_antiguedad(anios):
    """Antiguedad del cliente en grupos (nuevo, medio, veterano)."""
    if pd.isna(anios):
        return np.nan
    if anios < 5:
        return "0-4 años"
    elif anios < 10:
        return "5-9 años"
    elif anios < 20:
        return "10-19 años"
    else:
        return "20+ años"


def tasa_finalizacion(web, por="client_id"):
    """% de clientes (o visitas) de cada grupo que llegan a 'confirm'."""
    llega = (
        web.groupby(["variation", por])["process_step"]
        .apply(lambda pasos: (pasos == "confirm").any())
        .reset_index(name="completado")
    )
    resumen = llega.groupby("variation")["completado"].agg(["sum", "count", "mean"])
    resumen.columns = ["completados", "total", "tasa"]
    return resumen


def preparar_pasos(web, max_segundos=1800):
    """
    Ordeno cada visita por fecha y calculo:
    - paso_num: el numero del paso (start=0 ... confirm=4)
    - error: True si el paso es anterior al paso de antes (ha vuelto atras)
    - segundos: tiempo hasta el siguiente paso de la misma visita
    Quito tiempos de mas de 30 min porque seguramente el cliente se fue y volvio.
    """
    df = web.sort_values(["visit_id", "date_time"]).copy()
    df["paso_num"] = df["process_step"].map(ORDEN_PASOS)
    df["paso_anterior"] = df.groupby("visit_id")["paso_num"].shift()
    df["error"] = df["paso_num"] < df["paso_anterior"]

    siguiente = df.groupby("visit_id")["date_time"].shift(-1)
    df["segundos"] = (siguiente - df["date_time"]).dt.total_seconds()
    df.loc[df["segundos"] > max_segundos, "segundos"] = np.nan
    return df


def tiempo_por_paso(df_pasos):
    """Tiempo medio y mediano en cada paso (confirm no cuenta porque es el final)."""
    sin_confirm = df_pasos[df_pasos["process_step"] != "confirm"]
    tabla = (
        sin_confirm.groupby(["process_step", "variation"])["segundos"]
        .agg(["mean", "median"])
        .round(1)
        .unstack()
    )
    return tabla


def tasa_error(df_pasos):
    """Errores (pasos hacia atras) / total de pasos de cada grupo."""
    resumen = df_pasos.groupby("variation")["error"].agg(["sum", "count", "mean"])
    resumen.columns = ["errores", "pasos", "tasa"]
    return resumen


def cohen_h(p1, p2):
    """Tamaño del efecto para dos proporciones."""
    return 2 * np.arcsin(np.sqrt(p1)) - 2 * np.arcsin(np.sqrt(p2))
