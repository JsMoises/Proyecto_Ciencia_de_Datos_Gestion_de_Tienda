"""
Feature Engineering: funciones para crear features RFM, agregados por producto/cliente.
Entrada: dataframes de pandas (parquets leídos).
Salida: dataframes con features calculadas.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def calculate_rfm(df_ventas_customers: pd.DataFrame, reference_date=None) -> pd.DataFrame:
    """
    Calcula RFM (Recencia, Frecuencia, Monetario) por cliente.
    
    Parámetros:
    - df_ventas_customers: ventas con cliente_id
    - reference_date: fecha de referencia para recencia (default: hoy)
    
    Retorna:
    - DataFrame con columnas: cliente_id, recency_days, frequency, monetary
    """
    if reference_date is None:
        reference_date = pd.Timestamp.now()
    
    rfm = df_ventas_customers.groupby('cliente_id').agg({
        'fecha': [('max_fecha', 'max'), ('min_fecha', 'min')],
        'id': 'count',  # número de compras
        'total': ['sum', 'mean', 'std'],  # monetario
    }).reset_index()
    
    # Aplanar nombres de columnas
    rfm.columns = ['cliente_id', 'max_fecha', 'min_fecha', 'num_compras', 'total_monetario', 'avg_ticket', 'std_ticket']
    
    # Recency: días desde última compra
    rfm['recency_days'] = (reference_date - rfm['max_fecha']).dt.days
    
    # Frequency: número de compras
    rfm['frequency'] = rfm['num_compras']
    
    # Monetary: total gastado
    rfm['monetary'] = rfm['total_monetario']
    
    # Columnas útiles adicionales
    rfm['days_active'] = (rfm['max_fecha'] - rfm['min_fecha']).dt.days
    rfm['avg_days_between_purchases'] = rfm['days_active'] / (rfm['frequency'] - 1)
    rfm['avg_days_between_purchases'] = rfm['avg_days_between_purchases'].fillna(0)
    
    # Seleccionar columnas finales
    rfm_final = rfm[['cliente_id', 'recency_days', 'frequency', 'monetary', 
                     'avg_ticket', 'days_active', 'avg_days_between_purchases']].copy()
    
    return rfm_final

def rfm_scoring(rfm: pd.DataFrame, recency_segments=5, frequency_segments=5, monetary_segments=5) -> pd.DataFrame:
    """
    Asigna scores RFM (1-5) para segmentación de clientes.
    
    Parámetros:
    - rfm: DataFrame con columnas recency_days, frequency, monetary
    - *_segments: número de deciles/percentiles para cada métrica
    
    Retorna:
    - DataFrame original + columnas R_score, F_score, M_score, RFM_score
    """
    rfm_scored = rfm.copy()
    
    # Score de Recency (menor = mejor): bins descendentes
    rfm_scored['R_score'] = pd.qcut(rfm['recency_days'], q=recency_segments, labels=False, duplicates='drop')
    rfm_scored['R_score'] = recency_segments - rfm_scored['R_score']  # invertir (1=mejor)
    
    # Score de Frequency (mayor = mejor): bins ascendentes
    rfm_scored['F_score'] = pd.qcut(rfm['frequency'].rank(method='first'), 
                                      q=frequency_segments, labels=False, duplicates='drop') + 1
    
    # Score de Monetary (mayor = mejor): bins ascendentes
    rfm_scored['M_score'] = pd.qcut(rfm['monetary'].rank(method='first'), 
                                      q=monetary_segments, labels=False, duplicates='drop') + 1
    
    # Score RFM combinado (promedio)
    rfm_scored['RFM_score'] = (rfm_scored['R_score'] + rfm_scored['F_score'] + rfm_scored['M_score']) / 3
    
    return rfm_scored

def segment_customers(rfm_scored: pd.DataFrame) -> pd.DataFrame:
    """
    Segmenta clientes basado en RFM scores.
    
    Estrategia:
    - Champions: R≥4 y F≥4 (recientes y frecuentes)
    - Loyal: F≥3 (compradores frecuentes)
    - At_Risk: R<=2 y F>=2 (no recientes pero compradores)
    - Dormant: R<=2 (no han comprado recientemente)
    - Other: resto
    """
    segments = rfm_scored.copy()
    
    def assign_segment(row):
        if row['R_score'] >= 4 and row['F_score'] >= 4:
            return 'Champions'
        elif row['F_score'] >= 3:
            return 'Loyal_Customers'
        elif row['R_score'] <= 2 and row['F_score'] >= 2:
            return 'At_Risk'
        elif row['R_score'] <= 2:
            return 'Dormant'
        else:
            return 'Other'
    
    segments['segment'] = segments.apply(assign_segment, axis=1)
    
    return segments

def product_aggregates(df_ventas_all: pd.DataFrame) -> pd.DataFrame:
    """
    Calcula agregados por producto: volumen, ingresos, promedio de precio, popularidad.
    """
    prod_agg = df_ventas_all.groupby('producto_id').agg({
        'cantidad': ['sum', 'mean', 'count'],
        'total': ['sum', 'mean'],
    }).reset_index()
    
    prod_agg.columns = ['producto_id', 'total_quantity', 'avg_quantity', 'num_sales',
                        'total_revenue', 'avg_sale_value']
    
    # Revenue por tipo de venta
    for tipo in ['cliente', 'anonimo']:
        subset = df_ventas_all[df_ventas_all['tipo_venta'] == tipo]
        prod_tipo = subset.groupby('producto_id')['total'].sum().reset_index()
        prod_tipo.columns = ['producto_id', f'revenue_{tipo}']
        prod_agg = prod_agg.merge(prod_tipo, on='producto_id', how='left')
    
    prod_agg = prod_agg.fillna(0)
    
    return prod_agg

def cohort_analysis(df_ventas_customers: pd.DataFrame) -> pd.DataFrame:
    """
    Análisis de cohortes: agrupa clientes por mes de primera compra.
    Retorna matriz de retención (clientes activos por mes).
    """
    df_cohort = df_ventas_customers.copy()
    df_cohort['purchase_month'] = df_cohort['fecha'].dt.to_period('M')
    
    # Cohorte de cada cliente
    customer_cohort = df_cohort.groupby('cliente_id')['fecha'].min().dt.to_period('M').reset_index()
    customer_cohort.columns = ['cliente_id', 'cohort_month']
    
    # Merge y calcular meses desde primera compra
    df_cohort_merged = df_cohort.merge(customer_cohort, on='cliente_id')
    df_cohort_merged['months_since_cohort'] = (df_cohort_merged['purchase_month'] - df_cohort_merged['cohort_month']).apply(lambda x: x.n if hasattr(x, 'n') else 0)
    
    # Matriz de retención
    cohort_matrix = df_cohort_merged.groupby(['cohort_month', 'months_since_cohort'])['cliente_id'].nunique().unstack(fill_value=0)
    
    # Normalizar por tamaño de cohorte
    cohort_size = cohort_matrix.iloc[:, 0]
    cohort_retention = cohort_matrix.divide(cohort_size, axis=0)
    
    return cohort_retention

if __name__ == '__main__':
    # Test básico
    print("✅ Funciones de features cargadas exitosamente")
