# Plan de Ciencia de Datos - Proyecto de Gestión Empresarial

**Fecha:** Noviembre 2025  
**Objetivo:** Transformar sistema transaccional en plataforma de análisis e inteligencia de negocios

---

##  GLOSARIO DE SIGLAS 

Para ayudarte a entender el documento, aquí están las siglas más comunes:

| Sigla | Nombre Completo | Explicación Simple |
|-------|-----------------|-----|
| **ORM** | Object-Relational Mapping | Herramienta que convierte datos de BD a objetos Python. Ej: fila en tabla → objeto Cliente |
| **CRUD** | Create, Read, Update, Delete | Las 4 operaciones básicas: Crear, Leer, Actualizar, Eliminar |
| **ETL** | Extract, Transform, Load | Proceso: Extrae datos de BD → Transforma en formato análisis → Guarda en archivos |
| **RFM** | Recency, Frequency, Monetary | Método para segmentar clientes por: Cuándo compraron, cuántas veces, cuánto gastaron |
| **EDA** | Exploratory Data Analysis | Exploración inicial: ver gráficas, distribuciones, encontrar patrones |
| **SQL** | Structured Query Language | Lenguaje para hablar con bases de datos (SELECT, INSERT, DELETE) |
| **PII** | Personally Identifiable Information | Datos sensibles: nombres, emails, teléfonos. Se ocultan en logs |
| **FK** | Foreign Key | Referencia a otra tabla (ej: venta.cliente_id apunta a clientes.id) |
| **PK** | Primary Key | ID único de una tabla (ej: cliente.id, producto.id) |
| **CSV** | Comma-Separated Values | Formato de archivo: datos en filas/columnas separadas por comas |
| **KPI** | Key Performance Indicator | Métrica importante del negocio: Revenue, clientes activos, etc |
| **AOV** | Average Order Value | Ticket promedio: ingresos totales ÷ número de ventas |
| **CAC** | Customer Acquisition Cost | Cuánto cuesta ganar 1 cliente nuevo |
| **LTV** | Lifetime Value | Cuánto dinero genera 1 cliente en su vida útil |

---

## PARTE 1: FUNDAMENTOS DEL PROYECTO

### 1.1 Arquitectura General

El proyecto implementa una **arquitectura híbrida de dos capas**:

```
┌─────────────────────────────────────────────────┐
│           CAPA TRANSACCIONAL (ORM)              │
│  ┌────────────────────────────────────────────┐ │
│  │ SQLAlchemy ORM                             │ │
│  │ - CRUD de clientes, productos, ventas      │ │
│  │ - Validaciones en backend                  │ │
│  │ - Transacciones atómicas (rollback seguro) │ │
│  │ - Relaciones entre entidades               │ │
│  └────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────┘
              ↓ SQLite (gestion.db)
┌─────────────────────────────────────────────────┐
│    CAPA ANALÍTICA (SQLite3 Directo + Pandas)    │
│  ┌────────────────────────────────────────────┐ │
│  │ ETL Pipeline (src/etl.py)                  │ │
│  │ - Extracción bulk con SQL directo (rápido) │ │
│  │ - Limpieza y validación de datos           │ │
│  │ - Exportación a Parquet (comprimido)       │ │
│  └────────────────────────────────────────────┘ │
│              ↓                                   │
│  ┌────────────────────────────────────────────┐ │
│  │ Feature Engineering (src/features.py)      │ │
│  │ - RFM (Recency, Frequency, Monetary)       │ │
│  │ - Segmentación de clientes                 │ │
│  │ - Agregados por producto                   │ │
│  │ - Cohort analysis                          │ │
│  └────────────────────────────────────────────┘ │
│              ↓                                   │
│  ┌────────────────────────────────────────────┐ │
│  │ Análisis e Interpretación (Notebooks)      │ │
│  │ - EDA (Exploración de datos)               │ │
│  │ - RFM Analysis (Segmentación)              │ │
│  │ - Reportes ejecutivos                      │ │
│  └────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────┘
```

### 1.2 ¿Por qué esta arquitectura?

#### **Explicación de la arquitectura híbrida:**

Nuestro proyecto usa **dos herramientas diferentes para tareas diferentes**:

1. **Para aplicación interactiva (usuarios):** ORM (SQLAlchemy)
   - Cuando un vendedor crea un cliente o vende un producto
   - Necesitamos validaciones, seguridad, no perder datos
   
2. **Para análisis de datos:** SQLite3 directo + Pandas
   - Cuando un analista descarga todos los datos para reportes
   - Necesitamos rapidez, flexibilidad, no editamos nada

Es como tener 2 herramientas: un bolígrafo seguro para escritura (ORM) y una fotocopiadora rápida para lectura (SQL directo).

#### **¿Qué es ORM (Object-Relational Mapping)?**

ORM = Mapeo de Objetos a Relaciones. Es una herramienta que **traduce entre dos lenguajes**:
- **Python:** Objetos y métodos (Cliente, Producto, Venta)
- **Base de datos:** Tablas y filas

Ejemplo:
```python
# En Python (ORM):
cliente = Cliente(nombre="Juan", email="juan@mail.com")
cliente.compras_totales = 150.50

# En BD (SQL automático generado por ORM):
INSERT INTO clientes (nombre, email, compras_totales) 
VALUES ('Juan', 'juan@mail.com', 150.50)
```

#### **ORM (SQLAlchemy) para CRUD:**
- ✅ **Seguridad:** Previene SQL injection (ataques)
- ✅ **Validaciones:** Integradas en modelos (email válido, precios > 0)
- ✅ **Transacciones:** Rollback automático si hay error (todo o nada)
- ✅ **Relaciones:** Gestiona foreign keys automáticamente (FK = referencias)
- ❌ **Lento:** Para análisis masivo (cuando necesitas leer millones de filas)

#### **SQLite3 Directo para Análisis:**
- ✅ **3-4x más rápido:** Que ORM para lecturas masivas
- ✅ **SQL optimizado:** Escrito directamente para reportes
- ✅ **Menos memoria:** No crea objetos Python innecesarios
- ❌ **Requiere SQL manual:** Pero es read-only (solo lectura), sin riesgo

**Resumen:** ORM es seguro pero lento. SQL directo es rápido pero requiere cuidado. Usamos ambos: ORM para escribir datos (aplicación), SQL directo para leerlos (análisis).

---

## PARTE 2: TECNOLOGÍAS UTILIZADAS

### 2.1 Stack Tecnológico

Un **stack** es un conjunto de herramientas que trabajan juntas. Es como los ingredientes de una receta.

| Componente | Tecnología | Versión | Propósito | ¿Qué hace? |
|------------|-----------|---------|----------|-----------|
| **Base de datos** | SQLite | 3.x | Persistencia transaccional | Guarda datos de clientes, productos, ventas en un archivo |
| **ORM** | SQLAlchemy | 2.0+ | Gestión de CRUD | Permite escribir código Python en lugar de SQL |
| **Análisis de datos** | Pandas | 2.3+ | Transformación y análisis | Lee datos de BD y los manipula como tablas (Excel con esteroides) |
| **Almacenamiento columnar** | PyArrow/Parquet | - | Compresión eficiente de datos | Guarda datos en formato comprimido (como un ZIP) para análisis |
| **Visualización** | Matplotlib + Seaborn | - | Gráficas exploratorias | Crea gráficas (barras, líneas, scatter) para ver patrones |
| **Notebooks** | Jupyter Lab | 4.x | Documentación ejecutable | Cuaderno interactivo: combina código, resultados y explicaciones |
| **ML (futuro)** | Scikit-learn | 1.3+ | Modelos predictivos | Crea modelos: predice churn, segmenta clientes, etc |
| **UI** | InquirerPy | 0.3+ | Prompts interactivos validados | Menús bonitos en consola (preguntas validadas) |

### 2.2 Dependencias Principales

```
sqlalchemy==2.0.44
pandas==2.3.3
pyarrow==17.0.0
matplotlib==3.8.x
seaborn==0.13.x
scikit-learn==1.3.x
jupyter==1.0.0
```

---

## PARTE 3: MODELOS DE DATOS

**¿Qué es un modelo de datos?** Es la estructura de cómo guardamos información. Como un formulario: tiene campos (nombre, email) y reglas (email debe ser válido).

### 3.1 Entidades Principales

Una **entidad** es una "cosa" del mundo real que queremos guardar: Cliente, Producto, Venta.

#### **Cliente** (Información sobre quién compra)
```
Tabla: clientes
- id (INTEGER PRIMARY KEY)           ← ID único (PK = Primary Key)
- nombre (VARCHAR 100, NOT NULL)    ← Nombre obligatorio, máx 100 caracteres
- email (VARCHAR 100, UNIQUE, NULLABLE)   ← Email único (puede no existir)
- telefono (VARCHAR 20)              ← Teléfono (puede estar vacío)
- is_casual (BOOLEAN, default=False)  ← NUEVO: ¿Es cliente ocasional o regular?
- compras_totales (DECIMAL, default=0) ← Suma total de lo que gastó
- fecha_registro (DATETIME)          ← Cuándo se registró
```

**Explicación de cambios:**
- `is_casual=True`: Cliente que compra sin registrarse (venta rápida/anónima)
- `is_casual=False`: Cliente regular que queremos seguir en el tiempo (para RFM)

#### **Producto** (Qué vendemos)
```
Tabla: productos
- id (INTEGER PRIMARY KEY)              ← ID único
- nombre (VARCHAR 200, NOT NULL)       ← Qué es el producto
- descripcion (TEXT)                    ← Descripción larga
- precio (DECIMAL, NOT NULL)            ← Cuánto cuesta (siempre > 0)
- stock (INTEGER, NOT NULL)             ← Cuántas unidades hay (≥ 0)
- categoria (VARCHAR 100)               ← Categoría (Electrónica, Ropa, etc)
- fecha_creacion (DATETIME)             ← Cuándo se agregó
```

#### **Venta** (Lo que pasó: quién compró qué)
```
Tabla: ventas
- id (INTEGER PRIMARY KEY)              ← ID único de la venta
- cliente_id (INTEGER, FOREIGN KEY, NULLABLE)  ← NUEVO: FK = apunta a clientes.id (puede ser NULL)
- producto_id (INTEGER, FOREIGN KEY, NOT NULL) ← FK = apunta a productos.id
- cantidad (INTEGER, NOT NULL)          ← Cuántas unidades vendió
- total (DECIMAL, NOT NULL)             ← Precio final (después de descuento)
- descuento (DECIMAL, default=0)        ← Cuánto descuento se aplicó
- fecha (DATETIME)                      ← Cuándo fue la venta
- tipo_venta (VARCHAR: 'regular' | 'anonimo')  ← NUEVO: ¿Con cliente o sin?
```

**Explicación de cambios:**
- `cliente_id=NULL`: Venta anónima (cliente_id NULLABLE = puede estar vacío)
- `tipo_venta`: Nos ayuda a separar ventas regulares de anónimas en análisis

### 3.2 Relaciones

```
Cliente (1) ──── (N) Venta
  ↓
  Compras_totales se incrementa solo en ventas regulares

Producto (1) ──── (N) Venta
  ↓
  Stock se reduce en cada venta
```

---

## PARTE 4: MANAGERS (CRUD + VALIDACIONES)

### 4.1 ClienteManager

**Métodos principales:**
```python
crear(nombre, email, telefono, is_casual=False)
  └─ Validaciones:
     - Email: regex RFC + no duplicados
     - Nombre: max 100 chars
     - Teléfono: 7-20 chars, formato numérico
  └─ Retorna: Cliente creado o excepción

actualizar(cliente_id, nombre, email, telefono)
  └─ Igual validaciones que crear
  └─ Previene email duplicado
  └─ Logging: evita registrar PII

incrementar_compras(cliente_id, monto)
  └─ Solo para cliente_id != NULL
  └─ Atomicidad: una sesión

listar() / buscar(cliente_id) / eliminar(cliente_id)
```

**Vulnerabilidades corregidas:**
| Vulnerabilidad | Antes | Después |
|---|---|---|
| Email duplicado | ❌ Crash IntegrityError | ✅ Validación pre-venta |
| Email formato inválido | ❌ Se guardaba | ✅ Regex RFC |
| Nombre muy largo | ❌ Se cortaba en BD | ✅ Validación max 100 |
| Teléfono inválido | ❌ Se guardaba | ✅ Validación 7-20 chars |
| Cliente casual con descuento | ❌ Se aplicaba | ✅ Excluido de lógica descuentos |

### 4.2 ProductoManager

**Métodos principales:**
```python
crear(nombre, precio, stock, categoria)
  └─ Validaciones:
     - Precio > 0
     - Stock >= 0
     - Nombre no vacío

actualizar(producto_id, precio, stock)
  └─ Previene precio/stock negativos
  └─ Logging silencioso

listar() / buscar(producto_id)
```

**Vulnerabilidades corregidas:**
| Vulnerabilidad | Antes | Después |
|---|---|---|
| Precio negativo | ❌ Se guardaba | ✅ Validación precio > 0 |
| Stock negativo | ❌ Posible en actualizar | ✅ Validación stock >= 0 |
| Actualizar no existe | ❌ Crash | ✅ Excepción capturada |

### 4.3 VentaManager

**Métodos principales:**
```python
realizar_venta(cliente_id, producto_id, cantidad)
  └─ Soporta cliente_id=None (VENTA RÁPIDA/ANÓNIMA)
  └─ Validaciones:
     - cliente_id: si se proporciona, debe existir
     - cantidad > 0 y <= stock
     - producto existe
  └─ Lógica:
     - Si cliente_id != None:
       * Incrementar compras_totales
       * Aplicar descuentos por volumen
     - Si cliente_id = None:
       * No incrementar nada
       * Sin descuentos
  └─ Atomicidad: 1 sesión para venta + stock + compras

listar() / buscar_por_cliente(cliente_id)
```

**Vulnerabilidades corregidas:**
| Vulnerabilidad | Antes | Después |
|---|---|---|
| Cantidad > stock | ❌ Crash en venta | ✅ Validación pre-venta |
| Cantidad = 0 o negativa | ❌ Venta inválida | ✅ Rechazada |
| cliente_id inexistente | ❌ Crash ForeignKey | ✅ Validación existencia |
| Venta anónima crash | ❌ Atributo None error | ✅ Try-catch en main.py |
| Stock se reduce para casual | ❌ No se reducia | ✅ Se reduce igual |

---

## PARTE 5: EJEMPLO PRÁCTICO - ¿CÓMO FUNCIONA ORM?

### 5.1 Flujo de una Venta Regular

```python
from managers.venta_manager import VentaManager
from config.database import obtener_sesion

manager = VentaManager(obtener_sesion())

# Usuario intenta vender 5 unidades del producto 1 al cliente 2
resultado = manager.realizar_venta(
    cliente_id=2,
    producto_id=1,
    cantidad=5
)
```

**¿Qué pasa internamente?**

1. **Validación:** Cliente 2 existe? Producto 1 existe? Hay stock >= 5?
   ```python
   # En manager:
   cliente = session.query(Cliente).filter_by(id=2).first()
   if not cliente:
       raise ValueError("Cliente no existe")
   
   producto = session.query(Producto).filter_by(id=1).first()
   if not producto or producto.stock < 5:
       raise ValueError("Stock insuficiente")
   ```

2. **Crear registro Venta:** Inserta en tabla ventas
   ```python
   venta = Venta(
       cliente_id=2,
       producto_id=1,
       cantidad=5,
       total=producto.precio * 5,
       fecha=datetime.now()
   )
   session.add(venta)
   ```

3. **Actualizar Stock:** Reduce disponible
   ```python
   producto.stock -= 5  # ORM detecta cambio automáticamente
   ```

4. **Incrementar Compras:** Suma en cliente
   ```python
   cliente.compras_totales += producto.precio * 5
   ```

5. **Commit Transaccional:** Si todo OK, persiste en BD. Si hay error, ROLLBACK.
   ```python
   try:
       session.commit()
       print("✅ Venta registrada")
   except Exception as e:
       session.rollback()
       print("❌ Error:", e)
   finally:
       session.close()
   ```

### 5.2 Flujo de una Venta Anónima

```python
# cliente_id = None
resultado = manager.realizar_venta(
    cliente_id=None,  # <-- Sin cliente
    producto_id=3,
    cantidad=2
)
```

**¿Qué cambia?**

1. **Validación:** No chequea cliente (puede ser None)
   ```python
   if cliente_id and not session.query(Cliente).filter_by(id=cliente_id).first():
       raise ValueError("Cliente inválido")
   # Si cliente_id=None, salta esta validación
   ```

2. **Crear Venta igual:** Pero cliente_id=None en BD
   ```python
   venta = Venta(
       cliente_id=None,  # <-- Nullable
       producto_id=3,
       cantidad=2,
       total=producto.precio * 2,
       tipo_venta='anonimo'
   )
   ```

3. **NO incrementar Compras:** Cliente es None, no existe objeto para actualizar
   ```python
   if cliente:  # <-- Cliente es None, NO entra
       cliente.compras_totales += ...
   ```

4. **Stock se reduce igual**
5. **Commit normal**

---

## PARTE 6: ESTRATEGIA DATA SCIENCE - PLAN DE DATOS

### 6.1 Flujo ETL (Extract → Transform → Load)

```
┌────────────────────────────────────────┐
│  1. EXTRACTION (src/etl.py)            │
│     SQLite3 directo (lectura masiva )  │
│     ├─ SELECT clientes                 │
│     ├─ SELECT productos                │
│     ├─ SELECT ventas (todas)           │
│     └─ SELECT ventas (solo clientes)   │
└────────────────────────────────────────┘
             ↓
┌────────────────────────────────────────┐
│  2. TRANSFORMATION (Pandas)            │
│     ├─ Convertir tipos de datos        │
│     ├─ Detección de nulls              │
│     ├─ Validación de calidad           │
│     └─ Separación lógica               │
└────────────────────────────────────────┘
             ↓
┌────────────────────────────────────────┐
│  3. LOAD (Parquet + CSV)               │
│     data/processed/                    │
│     ├─ clientes.parquet                │
│     ├─ productos.parquet               │
│     ├─ ventas_all.parquet              │
│     └─ ventas_customers.parquet        │
└────────────────────────────────────────┘
```

### 6.2 Separación de Datos Transaccionales vs Analíticos

#### **¿Por qué separar?**

Separamos los datos en **2 grupos** porque tienen **propósitos diferentes**:

**ventas_all** (Todas las ventas = 28 registros):
- Incluye TODAS las ventas (regulares + anónimas)
- Usado para: ¿Qué productos se venden? ¿Cuánto dinero entra? Predicción de demanda
- Preguntas que responde: "¿Cuáles son los 10 productos más vendidos?" "¿Cuál es el ingreso total?"

**ventas_customers** (Solo ventas con cliente identificado = 19 registros):
- Solo ventas con cliente_id != NULL (excluye anónimas)
- Usado para: Análisis de clientes, RFM, marketing, churn
- Preguntas que responde: "¿Quiénes son nuestros mejores clientes?" "¿Quién se va?" "¿Cuánto gasta cada uno?"

**¿Por qué no usar todo junto?** Porque:
- En RFM necesitamos seguir cliente → si mezclamos con anónimas, nos perdemos en nulls
- Los anónimos distorsionan métricas: "ticket promedio" sería incorrecto si incluimos anónimas
- Es más fácil trabajar con datos limpios y separados

**Ejemplo:**
```
Venta #1: cliente_id=2, producto_id=5, cantidad=3, total=$45
  → Entra en ventas_all (para análisis de producto)
  → Entra en ventas_customers (para análisis de cliente)

Venta #2: cliente_id=NULL, producto_id=5, cantidad=1, total=$15 (ANÓNIMA)
  → Entra en ventas_all ✅ (para análisis de producto)
  → NO entra en ventas_customers ❌ (no sabemos quién es)
```

**Interpretación:**
- 28 ventas totales = dinero que entra (importante para negocio)
- 19 ventas con cliente = datos que sabemos de quién compra (importante para marketing)
- 9 ventas anónimas = gente que compró sin registrarse (oportunidad de conversión)

---

## PARTE 7: GRÁFICAS Y ANÁLISIS EXPLORATORIO

### 7.1 ¿Qué datos vs qué gráficas?

#### **CLIENTES (df_clientes)**

| Pregunta | Datos | Gráfica | Insight |
|----------|-------|---------|---------|
| ¿Cuántos clientes de cada tipo? | is_casual | Pie chart | % regulares vs casuales |
| ¿Distribución de compras totales? | compras_totales | Histograma | Mayoría hace pocas compras? |
| ¿Clientes con más ingresos? | compras_totales | Top 10 barplot | Pareto: 80/20 |

#### **PRODUCTOS (df_productos)**

| Pregunta | Datos | Gráfica | Insight |
|----------|-------|---------|---------|
| ¿Rango de precios? | precio | Histograma | Precios altos/bajos/medios |
| ¿Stock disponible? | stock | Boxplot | Hay faltantes? Sobrante? |
| ¿Productos por categoría? | categoria | Barplot | Concentración de portfolio |
| ¿Top productos por ingresos? | (en ventas) precio×cantidad | Top 10 barplot | Qué genera dinero |

#### **VENTAS (df_ventas_all)**

| Pregunta | Datos | Gráfica | Insight |
|----------|-------|---------|---------|
| ¿Ingresos por día? | fecha, total | Line chart | Tendencia temporal |
| ¿Ticket promedio? | total | Histograma | Mayoría compra poco/mucho? |
| ¿Ventas regular vs anónima? | tipo_venta | Pie chart | % conversión sin cliente |
| ¿Productos más vendidos? | producto_id, cantidad | Top 10 barplot | Best sellers |

#### **CLIENTES (df_ventas_customers - RFM)**

| Pregunta | Datos | Gráfica | Insight |
|----------|-------|---------|---------|
| ¿Cliente: Recency vs Frequency? | R, F, M | Scatter + tamaño | Segmentación RFM |
| ¿Distribución de segmentos? | Champions/Loyal/At_Risk/Dormant | Pie + barplot | Estrategia marketing |
| ¿Valor del cliente en tiempo? | M (Monetary) | Boxplot | Riqueza del cliente |

### 7.2 Matriz de Gráficas Planificadas

```
FASE 1: EDA (01_EDA.ipynb)
├─ Histogramas: Precio, Stock, Total venta, Cantidad
├─ Timeline: Ingresos por día (línea)
├─ Barplot: Top 10 productos
├─ Pie chart: Venta regular vs anónima
└─ Objetivo: Entender distribuciones

FASE 2: RFM (02_RFM_Analysis.ipynb)
├─ Scatter: Recency vs Frequency (tamaño=Monetary)
├─ Barplot: Conteo clientes por segmento
├─ Pie chart: % por segmento
├─ Boxplot: Monetary por segmento
└─ Objetivo: Segmentar para estrategia

FASE 3: REPORTES (03_Reports.ipynb - FUTURO)
├─ KPIs: Revenue, AOV (Average Order Value), RR (Retention Rate)
├─ Heatmap: Categoría × Mes
├─ Cohort table: Cohort × Mes (retention)
└─ Objetivo: Ejecutivos entienden negocio
```

---

## PARTE 8: MODELOS MATEMÁTICOS A EXPLORAR

### 8.1 RFM (Recency, Frequency, Monetary) - El Modelo Más Importante

**¿Qué es RFM?** Es una **fórmula para entender qué tipo de cliente tienes** analizando 3 aspectos:

$$R = \text{Recency} = \text{Días desde su última compra}$$
- **Explicación:** ¿Hace cuánto que no compra?
- **Ejemplo:** Cliente que compró hace 2 días = R = 2 (bueno). Cliente que compró hace 200 días = R = 200 (malo)

$$F = \text{Frequency} = \text{Número total de compras que hizo}$$
- **Explicación:** ¿Cuántas veces ha comprado?
- **Ejemplo:** Cliente con 15 compras = F = 15 (bueno). Cliente con 1 compra = F = 1 (malo)

$$M = \text{Monetary} = \text{Suma total de dinero gastado}$$
- **Explicación:** ¿Cuánto dinero ha invertido con nosotros?
- **Ejemplo:** Cliente que gastó $1000 = M = 1000 (bueno). Cliente que gastó $10 = M = 10 (malo)

#### **Scoring (Convertir a Números 1-5):**

Convertimos R, F, M a puntuaciones 1-5 (llamadas **quintiles**):
- **Puntuación 5:** Top 20% (lo mejor)
- **Puntuación 4:** Top 40%
- **Puntuación 3:** Top 60% (medio)
- **Puntuación 2:** Top 80%
- **Puntuación 1:** Bottom 20% (lo peor)

**Regla para interpretar:**
- R alto (5) = compró recientemente ✅ (mejor)
- F alto (5) = compra frecuentemente ✅ (mejor)
- M alto (5) = gasta mucho ✅ (mejor)

#### **Segmentación (Combinar R, F, M):**

Combinando los 3 scores, clasificamos clientes en **4 grupos principales**:

| Segmento | R | F | M | Significa | Acción |
|----------|---|---|---|-----------|--------|
| **Champions** 🏆 | ≥4 | ≥4 | ≥4 | Compraron hace poco, compraron mucho, gastaron mucho | Retener, VIP rewards, upsell (venderle más caro) |
| **Loyal** 💪 | ≥3 | ≥3 | ≥3 | Buen cliente, constante, genera ingresos | Cross-sell (venderle otros productos), bundled offers |
| **At Risk** ⚠️ | ≤2 | ≥2 | ≥3 | Fue cliente bueno pero no ha comprado recientemente (se va) | Campaña re-engagement, ofertas especiales |
| **Dormant** 💀 | ≤1 | ≤1 | ≤1 | Cliente antiguo que ya no compra (churned) | Win-back campaign, encuesta "¿Por qué no vuelves?" |

**Ejemplo real:**
```
Cliente A: R=5, F=5, M=5 → Champions (Nuestro mejor cliente, invertir en retener)
Cliente B: R=5, F=1, M=1 → No entra en RFM (compró recientemente pero poco)
Cliente C: R=1, F=5, M=5 → At Risk (fue nuestro mejor pero desapareció)
Cliente D: R=1, F=1, M=1 → Dormant (cliente viejo, probablemente churn)
```

### 8.2 Análisis de Cohortes (Cohort Analysis)

**¿Qué es una cohorte?** Un **grupo de clientes que se registraron en el mismo mes/período**.

**¿Para qué sirve?** Para entender **cómo se comportan los clientes en el tiempo**. Específicamente: ¿Qué % sigue comprando después de 1 mes, 2 meses, etc?

**Preguntas a responder:**

```
Ejemplo: Clientes que se registraron en NOVIEMBRE 2025

M0 (Nov): 100 clientes registrados
└─ ¿Cuántos compraron en Noviembre? 100% (todos)

M1 (Dic): De esos 100 de Nov
└─ ¿Cuántos compraron en Diciembre? 80% (20 se fueron)

M2 (Ene): De esos 100 de Nov
└─ ¿Cuántos compraron en Enero? 60% (40 se fueron)

Tabla de cohortes:
┌──────────┬─────────┬─────────┬─────────┐
│ Cohorte  │ M0 (%)  │ M1 (%)  │ M2 (%)  │
├──────────┼─────────┼─────────┼─────────┤
│ Nov 2025 │ 100%    │ 80%     │ 60%     │
│ Dic 2025 │ 100%    │ 75%     │  -      │
│ Ene 2026 │ 100%    │  -      │  -      │
└──────────┴─────────┴─────────┴─────────┘

Interpretación:
- Nov cohort pierde 20% en M1 y 40% en M2 (churn = pérdida)
- Dic cohort pierde 25% en M1 (algo mejor que Nov)
- Patrón: Mes 1 es crítico (pierden 20-25%), luego se estabiliza
```

**¿Cuándo usarlo?** Cuando quieres entender **retención** (qué % sigue siendo cliente).

---

### 8.3 Análisis de Pareto (Principio 80/20)

**¿Qué es?** Una **regla empírica** que dice: "El 20% de clientes genera el 80% de ingresos".

```python
# Ordenar clientes por Monetary descendente
clientes_sorted = df_clientes.sort_values('compras_totales', ascending=False)
clientes_sorted['pct_clientes'] = range(1, len(clientes_sorted)+1) / len(clientes_sorted) * 100
clientes_sorted['pct_ingresos_cumsum'] = clientes_sorted['compras_totales'].cumsum() / clientes_sorted['compras_totales'].sum() * 100

# Resultado ejemplo:
# Top 20% de clientes → 80% de ingresos (patrón típico Pareto)
# Top 10% de clientes → 60% de ingresos (concentración alta)
```

**Gráfica:** Curva de Lorenz (Pareto chart)

### 8.4 Análisis de Tendencia Temporal

**Modelos a probar:**

1. **Moving Average (Simple):**
   $$MA_t = \frac{\text{Venta}_t + \text{Venta}_{t-1} + \text{Venta}_{t-2}}{3}$$

2. **Exponential Smoothing:**
   $$S_t = \alpha \cdot \text{Venta}_t + (1-\alpha) \cdot S_{t-1}$$

3. **Linear Trend (sklearn):**
   ```python
   from sklearn.linear_model import LinearRegression
   # Ajusta línea: y = mx + b
   # m = pendiente (crecimiento/decrecimiento)
   ```

### 8.5 Clustering de Productos (Futuro)

**K-Means para agrupar productos por comportamiento:**

```python
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

# Features por producto:
# - Precio
# - Stock
# - Cantidad vendida
# - Ingresos totales
# - Margen (si lo tenemos)

X = df_productos[['precio', 'stock', 'qty_vendida', 'ingresos']].values
X_scaled = StandardScaler().fit_transform(X)

kmeans = KMeans(n_clusters=3, random_state=42)
df_productos['cluster'] = kmeans.fit_predict(X_scaled)

# Resultado: Productos Premium, Mid-range, Budget
```

---

## PARTE 9: TECNOLOGÍAS DE ANÁLISIS

### 9.1 Stack Analítico Propuesto

| Etapa | Tecnología | Por qué |
|-------|-----------|--------|
| **Carga datos** | Pandas `read_parquet()` | Rápido, comprimido, tipo-safe |
| **Limpieza** | Pandas (dropna, fillna) | Built-in, rápido |
| **Transformación** | Pandas (groupby, merge) | SQL-like, flexible |
| **RFM** | Pandas + custom functions | Sin dependencias externas |
| **Gráficas EDA** | Matplotlib + Seaborn | Integrado, profesional |
| **Gráficas interactivas** | Plotly (futuro) | Dashboards web |
| **ML (modelos)** | Scikit-learn | Estándar industria |
| **Documentación** | Jupyter Notebooks | Reproducible, ejecutable |

### 9.2 Pipeline Recomendado

```python
# 1. Cargar datos
df_ventas = pd.read_parquet('data/processed/ventas_customers.parquet')

# 2. Transformar (agregar features)
from src.features import calculate_rfm, rfm_scoring, segment_customers
rfm = calculate_rfm(df_ventas)
rfm_scored = rfm_scoring(rfm)
segments = segment_customers(rfm_scored)

# 3. Visualizar
import matplotlib.pyplot as plt
segments['segment'].value_counts().plot(kind='barh')
plt.show()

# 4. Exportar para reportes
segments.to_csv('data/processed/rfm_segments.csv', index=False)
```

---

## PARTE 10: INTERPRETACIÓN DE DATOS

### 10.1 ¿Cómo Interpretamos Resultados?

#### **Ejemplo 1: RFM Segments**

```
Resultado: 3 Champions, 8 Loyal, 4 At Risk, 0 Dormant

Interpretación:
✅ Positivo: 60% clientes (11/19) son Champions o Loyal
❌ Negativo: 21% (4/19) está At Risk, necesitan re-engagement
✅ Oportunidad: No hay Dormant → clientes no han churn totalmente

Acción:
→ Invertir en retener los 11 leales
→ Campaña especial para los 4 At Risk (ofertas, encuesta)
→ Monitorear próximo mes si alguien baja a At Risk
```

#### **Ejemplo 2: Pareto**

```
Resultado: Top 5 clientes (26%) generan 78% de ingresos

Interpretación:
✅ Concentración alta: negocio depende de pocos clientes
❌ Riesgo: Si pierdes 1 top cliente, impacto = 15% revenue

Acción:
→ Crear programa VIP para top 5
→ Diversificar cartera: crecer con 80% restante
→ Monitorear churn de top clientes mensualmente
```

#### **Ejemplo 3: Temporal**

```
Resultado: Ventas crecen 5% semana 1 → 2, luego caen 10% semana 2 → 3

Interpretación:
❓ Pregunta: ¿Es tendencia o variación normal?
   - Calcular moving average para suavizar
   - Comparar con mismo período año anterior
   
Acción:
→ Si es caída real: investigar qué pasó (stock, marketing, competencia)
→ Si es variación normal: no actuar
```

### 10.2 KPIs a Monitorear

```python
# Revenue Metrics
revenue_total = df_ventas['total'].sum()
aov = df_ventas['total'].mean()  # Average Order Value
revenue_por_cliente = df_clientes.groupby('id')['compras_totales'].sum()

# Customer Metrics
customer_count = len(df_clientes)
repeat_customers = (df_ventas.groupby('cliente_id').size() > 1).sum()
repeat_rate = repeat_customers / customer_count * 100

# Product Metrics
best_seller = df_ventas.groupby('producto_id')['cantidad'].sum().idxmax()
top_revenue_product = df_ventas.groupby('producto_id')['total'].sum().idxmax()

# Venta Rápida Metrics
anonymous_rate = (df_ventas_all['tipo_venta'] == 'anonimo').sum() / len(df_ventas_all) * 100

# Print
print(f"📊 KPIs:")
print(f"  Revenue: ${revenue_total:,.2f}")
print(f"  AOV: ${aov:.2f}")
print(f"  Clientes: {customer_count}")
print(f"  Repeat Rate: {repeat_rate:.1f}%")
print(f"  Ventas Anónimas: {anonymous_rate:.1f}%")
```

---

## PARTE 11: CRONOGRAMA DE IMPLEMENTACIÓN

### 11.1 Fases

| Fase | Entregable | Estado | Próximos Pasos |
|------|-----------|--------|----------------|
| **Fase 1: Cimientos** | OOP + Validaciones + Ventas Rápidas | ✅ COMPLETO | → Fase 2 |
| **Fase 2: ETL** | src/etl.py + src/features.py | ✅ COMPLETO | → Fase 3 |
| **Fase 3: EDA** | 01_EDA.ipynb + 02_RFM_Analysis.ipynb | ✅ CREADO | → Ejecutar y validar |
| **Fase 4: Reportes** | 03_Reports.ipynb (KPIs, cohorts) | 🔄 PENDIENTE | Dashboard ejecutivo |
| **Fase 5: ML (Futuro)** | Modelos predictivos (churn, forecast) | ❌ NO INICIADO | Scikit-learn |

---

## CONCLUSIÓN

Este proyecto demuestra cómo una aplicación transaccional puede transformarse en una plataforma de inteligencia de negocios usando:

1. **Arquitectura híbrida**: ORM para seguridad + SQLite3 directo para rendimiento
2. **Data pipeline reproducible**: ETL → Features → Análisis
3. **Segmentación basada en datos**: RFM para acciones de marketing concretas
4. **Interpretación científica**: Números que conducen a decisiones

---

## 📖 MINI GLOSARIO RÁPIDO (Para consultas rápidas)

**Terminología transaccional (CRUD):**
- **CRUD:** Crear, Leer, Actualizar, Eliminar datos
- **ORM:** Herramienta que traduce BD a código Python
- **Transacción:** Operación atómica (todo o nada)
- **Rollback:** Deshacer cambios si hay error

**Terminología de análisis:**
- **ETL:** Extraer → Transformar → Guardar datos
- **EDA:** Exploración: ver gráficas y patrones
- **RFM:** Método para segmentar clientes (Recency, Frequency, Monetary)
- **Cohorte:** Grupo de clientes por período
- **Pareto:** Principio 80/20 (minoría genera mayoría)

**Terminología técnica:**
- **PK (Primary Key):** ID único de tabla (ej: cliente.id = 1)
- **FK (Foreign Key):** Referencia a otra tabla (ej: venta.cliente_id = 1)
- **NULL:** Valor vacío (puede estar ausente)
- **Quintil:** Dividir en 5 grupos iguales (scoring 1-5)
- **Churn:** Clientes que se van (dejan de comprar)

**KPIs (Métricas importantes):**
- **Revenue:** Ingresos totales
- **AOV:** Ticket promedio (Revenue ÷ # ventas)Plan de Ciencia de Datos - Proyecto de Gestión Empresarial
Fecha: Noviembre 2025
Objetivo: Transformar sistema transaccional en plataforma de análisis e inteligencia de negocios
---