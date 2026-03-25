💼 VentasPro

VentasPro es una aplicación de escritorio desarrollada en Python con Tkinter para gestionar ventas, stock y gastos de manera visual, simple y eficiente.

Incluye paneles interactivos, métricas en tiempo real, gráficos y herramientas de análisis para ayudarte a tomar mejores decisiones en tu negocio.

🚀 Características principales
📊 Resumen
Vista general del negocio
Total de ventas, ingresos, ganancias y gastos
Comparación con el mes anterior
Progreso de meta mensual
➕ Nueva Venta
Registro rápido de ventas
Cálculo automático de ganancia
Validación y control de stock en tiempo real
📋 Historial
Lista completa de ventas
Filtros por fecha y búsqueda
Edición y eliminación de registros
Exportación a CSV y Excel
👕 Stock
Gestión de inventario por producto y talle
Alertas de stock bajo o agotado
Edición directa (doble clic)
💸 Gastos
Registro de gastos por categoría
Estadísticas mensuales
Filtros y edición
Exportación a CSV
🏆 Ranking
Productos más vendidos
Mejores días de ventas
Métricas clave del negocio
📈 Gráficos
Visualización de datos con Matplotlib
🧮 Calculadora
Herramienta integrada para cálculos rápidos
🛠️ Tecnologías utilizadas
Python 3
Tkinter (interfaz gráfica)
Matplotlib (gráficos)
JSON (persistencia de datos)
OpenPyXL (exportación a Excel)
📂 Estructura del proyecto
📁 proyecto/
│
├── ventas_app.py
├── ventas_data.json       # Base de datos
├── backups/               # Backups automáticos
│
└── README.md
💾 Persistencia de datos
Los datos se guardan en ventas_data.json
Se crean backups automáticos en la carpeta backups/
Se mantienen los últimos 10 backups
⚙️ Instalación
Clonar el repositorio:
git clone https://github.com/tu-usuario/ventaspro.git
cd ventaspro
Instalar dependencias:
pip install matplotlib openpyxl
Ejecutar la aplicación:
python ventas_app.py
🧠 Funcionalidades destacadas
✔ Interfaz moderna y oscura
✔ Navegación por sidebar
✔ Notificaciones tipo "toast"
✔ Cálculos automáticos
✔ Edición con doble clic
✔ Sistema de backups automático
