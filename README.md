# Proyecto de Gestión de Ventas y Análisis RFM

Sistema de gestión de tienda con análisis RFM (Recency, Frequency, Monetary) para segmentación de clientes.

## 🚀 Instalación y Configuración

### Requisitos previos
- Python 3.8 o superior
- pip (gestor de paquetes de Python)
- Git

### Pasos para ejecutar en cualquier máquina

#### 1. Clonar el repositorio
```bash
git clone https://github.com/JsMoises/Proyecto_Ciencia_de_Datos_Gestion_de_Tienda.git
cd Proyecto_Ciencia_de_Datos_Gestion_de_Tienda
```

#### 2. Crear un entorno virtual
```bash
# En Windows (PowerShell)
python -m venv entorno
.\entorno\Scripts\Activate.ps1

# En macOS/Linux
python3 -m venv entorno
source entorno/bin/activate
```

#### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

#### 4. Ejecutar la aplicación
```bash
python main.py
```

## 📊 Estructura del Proyecto

```
.
├── config/              # Configuración de base de datos
├── data/               # Datos raw y procesados
│   ├── raw/           # Datos originales (CSV)
│   └── processed/     # Datos procesados (Parquet, CSV)
├── modelos/           # Definición de modelos (Cliente, Producto, Venta)
├── managers/          # Lógica de negocio y gestión
├── interfaces/        # Interfaz de consola
├── reports/           # Generación de reportes
├── scripts/           # Scripts de prueba y migración
├── notebooks/         # Análisis exploratorio (Jupyter)
├── src/               # ETL y features
└── main.py            # Punto de entrada de la aplicación
```

## 🔧 Características

- Gestión de clientes, productos y ventas
- Análisis RFM automático para segmentación
- Generación de reportes en PDF y Excel
- Análisis exploratorio de datos (EDA)
- Interfaz de consola interactiva

## 📝 Uso

La aplicación proporciona un menú interactivo en consola para:
- Registrar clientes y productos
- Procesar ventas
- Generar análisis RFM
- Exportar reportes

## 🗄️ Base de Datos

El proyecto utiliza SQLite (`gestion.db`). La base de datos se crea automáticamente al ejecutar la aplicación por primera vez.

## 📚 Notebooks Jupyter

Para análisis exploratorio:
```bash
jupyter notebook notebooks/
```

- `01_EDA.ipynb` - Análisis exploratorio de datos
- `02_RFM_Analysis.ipynb` - Análisis detallado de segmentación RFM

## 🛠️ Tecnologías utilizadas

- **Python 3.13**
- **Pandas** - Análisis de datos
- **NumPy** - Computación numérica
- **Scikit-learn** - Machine Learning
- **Matplotlib/Seaborn** - Visualización
- **SQLite** - Base de datos
- **Jupyter** - Notebooks interactivos
- **ReportLab/openpyxl** - Generación de reportes

## 📦 Dependencias principales

Ver `requirements.txt` para la lista completa de dependencias.

## 🤝 Contribuciones

Para contribuir al proyecto, crea un fork, realiza tus cambios y envía un pull request.

## 📄 Licencia

Este proyecto está disponible bajo licencia MIT.

## 👤 Autor

**Jose Moises** - jose.choque@sistemas.edu.bo

## 📞 Soporte

Si encuentras problemas, abre un issue en el repositorio de GitHub.
