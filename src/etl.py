"""
ETL: Extrae datos de gestion.db usando SQLite3 directo (rendimiento).
Genera parquets separados para análisis (excluyendo ventas rápidas de RFM).
"""

import sqlite3
import pandas as pd
import os
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)

DB_PATH = 'gestion.db'
DATA_RAW = 'data/raw'
DATA_PROCESSED = 'data/processed'

def ensure_dirs():
    """Crear directorios si no existen."""
    os.makedirs(DATA_RAW, exist_ok=True)
    os.makedirs(DATA_PROCESSED, exist_ok=True)

def extract_clientes() -> pd.DataFrame:
    """Extrae tabla clientes (excluye casuales para análisis cliente)."""
    conn = sqlite3.connect(DB_PATH)
    query = """
    SELECT id, nombre, email, telefono, is_casual, compras_totales
    FROM clientes
    WHERE is_casual = 0
    ORDER BY id
    """
    df = pd.read_sql(query, conn)
    conn.close()
    logger.info(f"Extraídos {len(df)} clientes (excluidas casuales)")
    return df

def extract_productos() -> pd.DataFrame:
    """Extrae tabla productos."""
    conn = sqlite3.connect(DB_PATH)
    query = "SELECT id, nombre, precio, stock, categoria FROM productos ORDER BY id"
    df = pd.read_sql(query, conn)
    conn.close()
    logger.info(f"Extraídos {len(df)} productos")
    return df

def extract_ventas_all() -> pd.DataFrame:
    """Extrae TODAS las ventas (incluyendo anónimas para análisis de producto)."""
    conn = sqlite3.connect(DB_PATH)
    query = """
    SELECT 
        v.id,
        v.cliente_id,
        v.producto_id,
        v.cantidad,
        v.total,
        v.descuento,
        v.fecha,
        CASE WHEN v.cliente_id IS NULL THEN 'anonimo' ELSE 'cliente' END as tipo_venta
    FROM ventas v
    ORDER BY v.fecha
    """
    df = pd.read_sql(query, conn, parse_dates=['fecha'])
    conn.close()
    logger.info(f"Extraídas {len(df)} ventas totales")
    return df

def extract_ventas_customers() -> pd.DataFrame:
    """Extrae SOLO ventas de clientes identificados (para RFM/CLTV)."""
    conn = sqlite3.connect(DB_PATH)
    query = """
    SELECT 
        v.id,
        v.cliente_id,
        v.producto_id,
        v.cantidad,
        v.total,
        v.descuento,
        v.fecha,
        c.nombre as cliente_nombre,
        c.compras_totales,
        p.nombre as producto_nombre,
        p.precio as producto_precio
    FROM ventas v
    LEFT JOIN clientes c ON v.cliente_id = c.id
    LEFT JOIN productos p ON v.producto_id = p.id
    WHERE v.cliente_id IS NOT NULL
    ORDER BY v.fecha
    """
    df = pd.read_sql(query, conn, parse_dates=['fecha'])
    conn.close()
    logger.info(f"Extraídas {len(df)} ventas de clientes identificados")
    return df

def data_quality_checks(df_clientes, df_productos, df_ventas_all, df_ventas_customers):
    """Valida calidad de datos extraídos."""
    logger.info("\n=== Data Quality Checks ===")
    
    checks = {
        "clientes_count": len(df_clientes),
        "clientes_nulls": df_clientes.isnull().sum().sum(),
        "productos_count": len(df_productos),
        "productos_nulls": df_productos.isnull().sum().sum(),
        "ventas_all_count": len(df_ventas_all),
        "ventas_customers_count": len(df_ventas_customers),
        "ventas_anonimas": (df_ventas_all['tipo_venta'] == 'anonimo').sum(),
    }
    
    for check, value in checks.items():
        logger.info(f"  {check}: {value}")
    
    if df_clientes.isnull().any().any():
        logger.warning("  ⚠️  Valores NULL en clientes")
    if df_productos['precio'].min() < 0:
        logger.warning("  ⚠️  Precios negativos detectados")
    if (df_ventas_all['cantidad'] <= 0).any():
        logger.warning("  ⚠️  Cantidades <= 0 detectadas")

def export_parquet(df, path):
    """Exporta dataframe a parquet."""
    df.to_parquet(path, index=False, engine='pyarrow')
    logger.info(f"✅ Exportado: {path} ({len(df)} filas)")

def export_csv(df, path):
    """Exporta dataframe a CSV."""
    df.to_csv(path, index=False)
    logger.info(f"✅ Exportado: {path} ({len(df)} filas)")

def run_etl():
    """Ejecuta pipeline completo de ETL."""
    logger.info("=== INICIANDO ETL ===\n")
    
    ensure_dirs()
    
    # Extraer datos (SQLite3 directo — rápido)
    logger.info("Extrayendo datos de gestion.db...")
    df_clientes = extract_clientes()
    df_productos = extract_productos()
    df_ventas_all = extract_ventas_all()
    df_ventas_customers = extract_ventas_customers()
    
    # Validar calidad
    data_quality_checks(df_clientes, df_productos, df_ventas_all, df_ventas_customers)
    
    # Exportar datos procesados (Parquet para análisis rápido)
    logger.info("\nExportando datos procesados...")
    export_parquet(df_clientes, f"{DATA_PROCESSED}/clientes.parquet")
    export_parquet(df_productos, f"{DATA_PROCESSED}/productos.parquet")
    export_parquet(df_ventas_all, f"{DATA_PROCESSED}/ventas_all.parquet")
    export_parquet(df_ventas_customers, f"{DATA_PROCESSED}/ventas_customers.parquet")
    
    # Exportar también a CSV para facilidad
    export_csv(df_clientes, f"{DATA_RAW}/clientes.csv")
    export_csv(df_productos, f"{DATA_RAW}/productos.csv")
    export_csv(df_ventas_all, f"{DATA_RAW}/ventas_all.csv")
    
    logger.info("\n=== ETL COMPLETADO ===")
    logger.info(f"Timestamp: {datetime.now().isoformat()}")
    
    return {
        'clientes': df_clientes,
        'productos': df_productos,
        'ventas_all': df_ventas_all,
        'ventas_customers': df_ventas_customers,
    }

if __name__ == '__main__':
    run_etl()
