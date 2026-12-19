# Vanguard A/B test: ¿la web nueva hace que más clientes terminen el proceso?

Proyecto 2 del bootcamp de Data Analytics de Ironhack (Unit 11 - Statistics).

**Equipo:** Juan, Jordi y Edvalod

## Contexto

Vanguard (gestora de inversiones de EE. UU.) probó un rediseño de su proceso online: una interfaz más moderna y mensajes de ayuda dentro de cada paso. Para saber si funcionaba hicieron un **A/B test** entre el **15/03/2017 y el 20/06/2017**:

- **Control**: proceso de siempre.
- **Test**: proceso nuevo.

Los dos grupos pasan por los mismos pasos: `start → step_1 → step_2 → step_3 → confirm`.

**Pregunta:** ¿el diseño nuevo consigue que más clientes completen el proceso? ¿Y lo suficiente como para que compense el coste?

## Datos

| Dataset | Qué tiene | Filas |
|---|---|---|
| `df_final_demo` | perfil del cliente (edad, género, antigüedad, saldo, cuentas, llamadas, logins) | 70.609 |
| `df_final_experiment_clients` | grupo de cada cliente (Test / Control) | 70.609 |
| `df_final_web_data` (pt_1 + pt_2) | cada paso que hace un cliente en la web, con fecha y hora | 755.405 |

Fuente: [data-bootcamp-v4/lessons · files_for_project](https://github.com/data-bootcamp-v4/lessons/tree/main/5_6_eda_inf_stats_tableau/project/files_for_project)

### Limpieza
- Quito 14 clientes sin datos en `demo`.
- Género: `U` (34%) y `X` (3 clientes) pasan a "Desconocido".
- Quito 20.109 clientes sin grupo (no participaron en el experimento).
- Quito 10.764 filas duplicadas en la web y paso `date_time` a fecha.
- Me quedo con **50.500 clientes** (26.968 Test / 23.532 Control) y **317.235 pasos**.
- Tiempo por paso = tiempo hasta el siguiente paso de la misma visita; quito los tiempos de más de 30 minutos.
- Error = el cliente pasa a un paso anterior al que estaba.

## Estructura del repo

```
vanguard-ab-test/
├── data/
│   ├── raw/          datos originales (no se suben, ver .gitignore)
│   └── clean/        csv limpios que genera cleaning.py
├── notebooks/
│   ├── 01_eda_limpieza.ipynb   exploración, limpieza, demografía y comportamiento
│   ├── 02_kpis.ipynb           tasa de finalización, tiempos, errores
│   └── 03_hipotesis.ipynb      contrastes de hipótesis y evaluación del experimento
├── src/
│   ├── funciones.py   funciones que uso en los notebooks
│   └── cleaning.py    limpieza completa con main()
├── images/            gráficos de los notebooks
├── tableau/           dashboard de Tableau
└── requirements.txt
```

### Cómo ejecutarlo
1. Copiar los 4 `.txt` de la fuente en `data/raw/`.
2. `pip install -r requirements.txt`
3. Desde la raíz del repo: `python src/cleaning.py`
4. Abrir los notebooks en orden (01, 02, 03).

## Resultados

### ¿Quiénes son los clientes?
- Edad media **47 años**; el grupo más grande es el de **60+** (25%).
- Son clientes **de larga duración**: mediana de **11 años** en Vanguard; solo un 7,5% lleva menos de 5.
- Género equilibrado, aunque un 34% es desconocido.
- Los **jóvenes completan más** el proceso (71% en 18-29 vs 63% en 60+).

### KPIs

| KPI | Control | Test |
|---|---|---|
| Tasa de finalización (clientes) | 65,6% | **69,3%** |
| Tasa de error (pasos hacia atrás) | **6,9%** | 9,2% |
| Tiempo start → confirm (mediana) | 4,6 min | **4,2 min** |
| Pasos por cliente | 6,0 | 6,6 |

### Contrastes de hipótesis (α = 0,05)

| Hipótesis | Test | p-valor | Resultado |
|---|---|---|---|
| Test completa más que Control | z-test 2 proporciones | 3,5·10⁻¹⁹ | Sí, significativo (+3,7 pts, IC 95% 2,9–4,5) |
| La mejora supera +5 pts (umbral de coste) | z-test con `value=0.05` | 0,999 | No llega |
| La tasa de error es distinta | z-test 2 proporciones | ≈ 0 | Sí, Test tiene más errores |
| La edad media es igual en los dos grupos | t de Welch / Mann-Whitney | 0,016 | diferencia de 0,3 años, irrelevante en la práctica |

### Evaluación del experimento
- Perfiles de los dos grupos casi idénticos → la aleatorización parece correcta.
- Pero el reparto **no es 50/50** (53,4% Test / 46,6% Control).
- Muestra de sobra: con unos 2.000 clientes por grupo bastaba (power analysis); potencia post-hoc ≈ 1.
- La mayoría de clientes entra en marzo-abril y **la ventaja del Test baja cada mes** (+5,2 pts en marzo, +0,5 en junio): posible efecto novedad.
- Datos que faltan: dispositivo, coste del rediseño, valor de cada proceso completado, satisfacción del cliente, mensajes de error de cada paso.

## Conclusión

El diseño nuevo **mejora la finalización de forma significativa**, pero **no alcanza la mejora mínima del 5%** que Vanguard pide para que compense el coste, y **aumenta las vueltas atrás**.

**Recomendación:** no lanzarlo tal cual. Revisar el primer paso (donde más se vuelve a `start`) y repetir el test con un reparto 50/50 y más tiempo para comprobar si la mejora se mantiene.

## Enlaces
- Tablero Kanban (Trello): _pendiente_
- Presentación: _pendiente_
- Dashboard de Tableau Public: _pendiente_
