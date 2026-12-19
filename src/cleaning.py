# script de limpieza: lee los datos en bruto y guarda los csv limpios en data/clean
# se ejecuta desde la raiz del repo:  python src/cleaning.py

import pandas as pd
from funciones import cargar_datos, grupo_edad, grupo_antiguedad, preparar_pasos


def limpiar_demo(demo):
    demo = demo.copy()
    # hay 14-15 clientes sin ningun dato, los quito
    demo = demo.dropna(subset=["clnt_age", "clnt_tenure_yr"])
    # U = unknown y X solo son 3, los junto como "Desconocido"
    demo["gendr"] = demo["gendr"].replace({"U": "Desconocido", "X": "Desconocido",
                                           "M": "Hombre", "F": "Mujer"})
    demo["grupo_edad"] = demo["clnt_age"].apply(grupo_edad)
    demo["grupo_antiguedad"] = demo["clnt_tenure_yr"].apply(grupo_antiguedad)
    return demo


def limpiar_experimento(experiment):
    experiment = experiment.rename(columns={"Variation": "variation"})
    # los que no tienen grupo no estaban en el experimento -> fuera
    return experiment.dropna(subset=["variation"])


def limpiar_web(web, experiment):
    web = web.drop_duplicates().copy()
    web["date_time"] = pd.to_datetime(web["date_time"])
    # me quedo solo con los clientes del experimento
    web = web.merge(experiment, on="client_id", how="inner")
    return web


def tabla_clientes(df_pasos, demo):
    """Una fila por cliente con lo que ha hecho + su perfil (es la que uso en Tableau)."""
    por_cliente = df_pasos.groupby(["client_id", "variation"]).agg(
        completado=("process_step", lambda s: (s == "confirm").any()),
        n_pasos=("process_step", "count"),
        n_errores=("error", "sum"),
        n_visitas=("visit_id", "nunique"),
        segundos_total=("segundos", "sum"),
    ).reset_index()
    return por_cliente.merge(demo, on="client_id", how="left")


def tabla_pasos_tableau(df_pasos, demo):
    """Tabla resumida por grupo, paso, edad y genero para los graficos de Tableau."""
    df = df_pasos.merge(demo[["client_id", "grupo_edad", "gendr"]], on="client_id", how="left")
    resumen = df.groupby(["variation", "process_step", "grupo_edad", "gendr"]).agg(
        pasos=("process_step", "count"),
        errores=("error", "sum"),
        segundos_medio=("segundos", "mean"),
        clientes=("client_id", "nunique"),
    ).reset_index()
    return resumen


def main():
    demo, experiment, web = cargar_datos("data/raw/")
    demo = limpiar_demo(demo)
    experiment = limpiar_experimento(experiment)
    web = limpiar_web(web, experiment)
    pasos = preparar_pasos(web)

    clientes = tabla_clientes(pasos, demo)

    pasos.to_csv("data/clean/web_experimento.csv", index=False)
    clientes.to_csv("data/clean/clientes_experimento.csv", index=False)
    tabla_pasos_tableau(pasos, demo).to_csv("data/clean/pasos_tableau.csv", index=False)
    print("web limpia:", pasos.shape)
    print("clientes:", clientes.shape)


if __name__ == "__main__":
    main()
