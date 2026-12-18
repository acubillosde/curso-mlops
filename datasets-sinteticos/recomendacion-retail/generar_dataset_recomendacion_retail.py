"""
Genera un dataset sintetico de interacciones usuario-producto para un
retailer de e-commerce (Caso Harvard B), con estacionalidad simulada
(picos en Black Friday, Navidad y "vuelta al cole") pensado para labs
de sistemas de recomendacion y feature engineering
(04-stack-tecnico/guia-seleccion-herramientas.md).

Todos los datos son 100% sinteticos. Reproducible: semilla fija = 42.

--------------------------------------------------------------------------
Ademas de generar el dataset limpio (igual que antes), este script
construye una version "legacy" de las tres tablas fuente (interacciones,
catalogo de productos, catalogo de usuarios) e intenta insertarlas en
raw_retail.* (bodega de infra-curso-mlops/infra/docker) -- ver
infra-curso-mlops/infra/etl-raw-a-curated/retail.sql para como se resuelve esa friccion
sin perder informacion.
"""

import os
from pathlib import Path

import numpy as np
import pandas as pd
from faker import Faker

SEED = 42
rng = np.random.default_rng(SEED)
fake = Faker("es_MX")
Faker.seed(SEED)

N_USUARIOS = 1000
N_PRODUCTOS = 200
DIAS_HISTORIA = 365  # un anio completo, para ver estacionalidad
FECHA_INICIO = pd.Timestamp("2023-01-01")

CATEGORIAS = [
    "electronica", "hogar", "moda", "belleza", "deportes",
    "juguetes", "libros", "supermercado", "mascotas", "utiles_escolares",
]

CATEGORIA_PESOS_BASE = np.array([0.14, 0.12, 0.18, 0.10, 0.10, 0.08, 0.06, 0.12, 0.05, 0.05])


def generar_catalogo_productos(n: int) -> pd.DataFrame:
    categorias = rng.choice(CATEGORIAS, size=n, p=CATEGORIA_PESOS_BASE)
    precio_base = np.round(rng.lognormal(mean=3.2, sigma=0.9, size=n), 2)
    precio_base = np.clip(precio_base, 3, 1200)
    return pd.DataFrame(
        {
            "product_id": [f"PROD-{i:04d}" for i in range(n)],
            "categoria": categorias,
            "precio_base": precio_base,
            "rating_promedio_catalogo": np.round(np.clip(rng.normal(4.1, 0.5, size=n), 1, 5), 2),
        }
    )


def factor_estacional(fecha: pd.Timestamp, categoria: str) -> float:
    """Multiplicador de actividad segun la epoca del anio y la categoria."""
    doy = fecha.dayofyear
    factor = 1.0

    # Black Friday / Cyber Monday (finales de noviembre)
    if 325 <= doy <= 332:
        factor *= 4.5 if categoria == "electronica" else 3.0

    # Navidad / fin de anio (1-24 dic compras, 26-31 dic caida)
    if 335 <= doy <= 358:
        factor *= 2.8 if categoria in ("juguetes", "moda", "electronica") else 1.8
    if doy >= 360:
        factor *= 0.5

    # Vuelta al cole (finales de enero en el hemisferio sur del dataset
    # se simula en dos ventanas: ene y ago, para cubrir ambos hemisferios)
    if (20 <= doy <= 45) or (210 <= doy <= 235):
        factor *= 3.2 if categoria == "utiles_escolares" else 1.2

    # Dia de las madres (aprox. segundo domingo de mayo, ~doy 130-135)
    if 128 <= doy <= 136:
        factor *= 2.5 if categoria in ("belleza", "hogar") else 1.1

    # Estacionalidad semanal: fines de semana con mas trafico
    if fecha.dayofweek >= 5:
        factor *= 1.35

    return factor


def main():
    productos = generar_catalogo_productos(N_PRODUCTOS)

    usuarios = pd.DataFrame(
        {
            "user_id": [f"USR-{i:05d}" for i in range(N_USUARIOS)],
            "segmento": rng.choice(
                ["nuevo", "recurrente", "vip"], size=N_USUARIOS, p=[0.35, 0.50, 0.15]
            ),
            "ciudad": [fake.city() for _ in range(N_USUARIOS)],
        }
    )
    # Los usuarios VIP y recurrentes interactuan mas
    peso_actividad = usuarios["segmento"].map({"nuevo": 0.6, "recurrente": 1.0, "vip": 2.2}).to_numpy()

    fechas = pd.date_range(FECHA_INICIO, periods=DIAS_HISTORIA, freq="D")

    registros = []
    for fecha in fechas:
        # numero base de interacciones ese dia, escalado por estacionalidad promedio
        factor_dia = np.mean([factor_estacional(fecha, c) for c in CATEGORIAS])
        n_interacciones_dia = int(rng.poisson(lam=140 * factor_dia))

        if n_interacciones_dia == 0:
            continue

        user_idx = rng.choice(N_USUARIOS, size=n_interacciones_dia, p=peso_actividad / peso_actividad.sum())
        prod_idx = rng.integers(0, N_PRODUCTOS, size=n_interacciones_dia)

        for u_i, p_i in zip(user_idx, prod_idx):
            categoria = productos.loc[p_i, "categoria"]
            f_est = factor_estacional(fecha, categoria)

            # a mayor factor estacional, mayor probabilidad de que la
            # interaccion escale de "view" a "cart"/"purchase"
            p_purchase = np.clip(0.05 * f_est, 0.02, 0.55)
            p_cart = np.clip(0.12 * f_est, 0.05, 0.45)
            evento = rng.choice(
                ["view", "cart", "purchase"],
                p=[max(1 - p_cart - p_purchase, 0.05), p_cart, p_purchase] /
                  np.sum([max(1 - p_cart - p_purchase, 0.05), p_cart, p_purchase]),
            )

            precio = productos.loc[p_i, "precio_base"]
            descuento = 0.0
            if fecha.dayofyear in range(325, 333):
                descuento = rng.uniform(0.15, 0.45)
            elif fecha.dayofyear in range(335, 359):
                descuento = rng.uniform(0.05, 0.30)

            precio_final = round(precio * (1 - descuento), 2)

            rating = None
            if evento == "purchase" and rng.random() < 0.4:
                rating = int(np.clip(rng.normal(4.2, 0.9), 1, 5))

            registros.append(
                (
                    fecha.date().isoformat(),
                    usuarios.loc[u_i, "user_id"],
                    usuarios.loc[u_i, "segmento"],
                    productos.loc[p_i, "product_id"],
                    categoria,
                    evento,
                    round(precio_final, 2),
                    round(descuento, 3),
                    rating,
                )
            )

    df = pd.DataFrame(
        registros,
        columns=[
            "fecha", "user_id", "segmento_usuario", "product_id", "categoria",
            "evento", "precio_final", "descuento_aplicado", "rating",
        ],
    )
    df = df.sort_values("fecha").reset_index(drop=True)
    df.insert(0, "interaction_id", [f"INT-{i:07d}" for i in range(len(df))])

    # Respaldo de referencia rapida (SOLO docente -- ver
    # datasets-sinteticos/_csv-legacy/README.md).
    dir_legacy = Path(__file__).resolve().parents[1] / "_csv-legacy"
    dir_legacy.mkdir(parents=True, exist_ok=True)
    df.to_csv(dir_legacy / "recomendacion_retail.csv", index=False)
    productos.to_csv(dir_legacy / "catalogo_productos.csv", index=False)
    usuarios.to_csv(dir_legacy / "catalogo_usuarios.csv", index=False)

    # Nota de transicion: se conserva tambien la ubicacion original hasta
    # que la Fase 4 (migrar labs/notebooks a Postgres) este lista.
    df.to_csv("recomendacion_retail.csv", index=False)
    productos.to_csv("catalogo_productos.csv", index=False)
    usuarios.to_csv("catalogo_usuarios.csv", index=False)

    print(f"Dataset generado: recomendacion_retail.csv ({len(df)} filas)")
    print(df["evento"].value_counts(normalize=True))
    print("Interacciones por mes:")
    print(pd.to_datetime(df["fecha"]).dt.to_period("M").value_counts().sort_index())

    insertar_en_warehouse(
        construir_interacciones_raw_legacy(df, rng),
        construir_catalogo_productos_raw_legacy(productos, rng),
        construir_catalogo_usuarios_raw_legacy(usuarios, rng),
    )


def construir_interacciones_raw_legacy(df: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    """Version "legacy" de las interacciones: precio_final como texto con
    separador decimal inconsistente (fld_015), nulos no documentados en
    precio_final SOLO para eventos 'view' (no afecta ningun calculo de
    ingreso/ticket de los exhibits, que usan solo 'purchase'), y filas
    duplicadas por una recarga de lote sin resolver.
    """
    d = df.copy()
    n = len(d)

    usar_coma = rng.random(n) < 0.5
    d["fld_015"] = [
        f"{p:.2f}".replace(".", ",") if coma else f"{p:.2f}"
        for p, coma in zip(d["precio_final"], usar_coma)
    ]
    d = d.drop(columns=["precio_final"])

    idx_view = d.index[d["evento"] == "view"].to_numpy()
    if len(idx_view) > 0:
        idx_nulos = rng.choice(idx_view, size=max(1, int(len(idx_view) * 0.01)), replace=False)
        d.loc[idx_nulos, "fld_015"] = ""

    hoy = pd.Timestamp.today().normalize()
    d["lote_origen"] = f"ECOM_RETAIL_{hoy.strftime('%Y%m%d')}_v2"
    d["fecha_carga_batch"] = hoy

    idx_dup = rng.choice(n, size=max(1, int(n * 0.01)), replace=False)
    duplicados = d.iloc[idx_dup].copy()
    duplicados["lote_origen"] = f"ECOM_RETAIL_{hoy.strftime('%Y%m%d')}_v1"
    duplicados["fecha_carga_batch"] = hoy - pd.Timedelta(days=1)
    # error de captura en la carga v1: precio truncado a un solo decimal
    duplicados["fld_015"] = duplicados["fld_015"].apply(
        lambda s: s[:-1] if isinstance(s, str) and len(s) > 1 else s
    )

    return pd.concat([duplicados, d], ignore_index=True)


def construir_catalogo_productos_raw_legacy(
    productos: pd.DataFrame, rng: np.random.Generator
) -> pd.DataFrame:
    """`categoria` con espacios sobrantes en ~15% de las filas -- un
    tipo de friccion distinto (y mas leve) al de la tabla de
    interacciones, tipico de una tabla de catalogo mantenida a mano."""
    d = productos.copy()
    con_espacios = rng.random(len(d)) < 0.15
    d["categoria"] = [
        f" {c} " if espacio else c for c, espacio in zip(d["categoria"], con_espacios)
    ]
    return d


def construir_catalogo_usuarios_raw_legacy(
    usuarios: pd.DataFrame, rng: np.random.Generator
) -> pd.DataFrame:
    """`segmento` con capitalizacion inconsistente -- simula que el
    sistema de identidad de usuario es distinto del sistema de
    e-commerce que genera las interacciones, y cada uno normaliza
    distinto."""
    variantes = {
        "nuevo": ["nuevo", "Nuevo", "NUEVO"],
        "recurrente": ["recurrente", "Recurrente"],
        "vip": ["vip", "VIP", "Vip"],
    }
    d = usuarios.copy()
    d["segmento"] = [
        variantes[valor][rng.integers(0, len(variantes[valor]))] for valor in d["segmento"]
    ]
    return d


def insertar_en_warehouse(
    df_interacciones_raw: pd.DataFrame,
    df_productos_raw: pd.DataFrame,
    df_usuarios_raw: pd.DataFrame,
) -> bool:
    """Trunca e inserta las tres tablas en raw_retail.*. Devuelve True si
    tuvo exito, False si no se pudo conectar (el respaldo CSV ya se
    genero de todas formas)."""
    from sqlalchemy import create_engine, text

    host = os.environ.get("WAREHOUSE_HOST", "localhost")
    port = os.environ.get("WAREHOUSE_PORT", "5433")
    db = os.environ.get("WAREHOUSE_DB_NAME", "dw_curso_mlops")
    user = os.environ.get("DATA_STEWARD_RETAIL_USER", "data_steward_retail")
    password = os.environ.get("DATA_STEWARD_RETAIL_PASSWORD")

    if not password:
        print(
            "Aviso: no se definio DATA_STEWARD_RETAIL_PASSWORD -- se omite la "
            "carga a la bodega de datos. Ver infra-curso-mlops/infra/docker/.env.example."
        )
        return False

    url = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db}"
    try:
        engine = create_engine(url, connect_args={"connect_timeout": 5})
        with engine.begin() as conn:
            conn.execute(text("TRUNCATE TABLE raw_retail.interacciones_src RESTART IDENTITY"))
            conn.execute(text("TRUNCATE TABLE raw_retail.catalogo_productos_src"))
            conn.execute(text("TRUNCATE TABLE raw_retail.catalogo_usuarios_src"))
        df_interacciones_raw.to_sql(
            "interacciones_src", engine, schema="raw_retail", if_exists="append", index=False
        )
        df_productos_raw.to_sql(
            "catalogo_productos_src", engine, schema="raw_retail", if_exists="append", index=False
        )
        df_usuarios_raw.to_sql(
            "catalogo_usuarios_src", engine, schema="raw_retail", if_exists="append", index=False
        )
        print(
            f"Insertadas {len(df_interacciones_raw)} interacciones, "
            f"{len(df_productos_raw)} productos y {len(df_usuarios_raw)} usuarios "
            "en raw_retail.*."
        )
        print(
            "Siguiente paso: correr infra-curso-mlops/infra/etl-raw-a-curated/retail.sql "
            "(con el rol data_steward_retail)."
        )
        return True
    except Exception as exc:
        print(f"Aviso: no se pudo conectar a la bodega de datos ({exc}).")
        print("¿Esta corriendo 'docker compose up -d' en infra-curso-mlops/infra/docker?")
        return False


if __name__ == "__main__":
    main()
