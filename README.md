# QuickLunch — Administración y Reportabilidad

**Versión de entrega:** v2.0-EV4 (línea base: v1.0-EV3)  
**Asignatura:** Ingeniería de Software  
**Carrera:** Analista Programador — INACAP

**Integrantes:**
- Jorge González
- Carlos Liendro
- Juan Quispe

## 1. Descripción del proyecto

QuickLunch es un sistema académico de gestión de pedidos de almuerzo para un casino corporativo.

Este repositorio contiene el **Módulo D: Administración y Reportabilidad**, desarrollado para la Evaluación Sumativa N.º 3.

Su objetivo es permitir que usuarios administrativos consulten pedidos almacenados, apliquen filtros, visualicen indicadores, exporten información y revisen registros de auditoría.

El módulo incluye:

- Inicio y cierre de sesión mediante Django.
- Control de acceso administrativo mediante `is_staff`.
- Panel con indicadores de pedidos totales, confirmados, cancelados y porciones confirmadas.
- Filtros por fecha de servicio, estado y trabajador.
- Visualización de productos más solicitados, pedidos por día y proporción de confirmados contra cancelados.
- Exportación CSV que respeta los filtros aplicados.
- Auditoría de consultas y exportaciones.
- Persistencia mediante MariaDB.
- Pruebas automatizadas unitarias y de integración.

**Alcance:** este módulo no incluye la creación operativa de pedidos, gestión de menús ni preparación de almuerzos. Estas funcionalidades corresponden a otros módulos del sistema QuickLunch.

## 2. Tecnologías utilizadas

| Tecnología | Versión o descripción |
|---|---|
| Python | 3.14 |
| Django | 6.1.3 |
| MariaDB | 10.11 o superior |
| mysqlclient | 2.3.2 |
| python-dotenv | 1.2.4 |
| HTML5 | Estructura de interfaces |
| CSS3 | Presentación y estilos |
| JavaScript | Interacciones y navegación |
| XAMPP | Entorno local para MariaDB |

Las dependencias de Python se encuentran declaradas en `requirements.txt`.

## 3. Requisitos previos

Antes de instalar QuickLunch, se necesita:

- Python 3.14 instalado.
- MariaDB 10.11 o superior, con el servicio iniciado.
- XAMPP o una instalación equivalente de MariaDB.
- Git para clonar el repositorio.
- Un navegador web moderno.
- Windows 10/11 con PowerShell, para seguir los comandos de esta guía.

## 4. Instalación y configuración

### 4.1 Descargar el proyecto

Clonar el repositorio desde GitHub:

```powershell
git clone https://github.com/Jorge-Gonzalez2/ModuloAdministracion.git
cd ModuloAdministracion
```

También se puede descargar el repositorio como ZIP y extraerlo.

Todos los comandos siguientes deben ejecutarse desde la carpeta que contiene `manage.py`.

### 4.2 Crear el entorno virtual

```powershell
python -m venv .venv
```

Activarlo en PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Si PowerShell bloquea la activación, habilitarla temporalmente para la sesión:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 4.3 Instalar las dependencias

Con el entorno virtual activo:

```powershell
python -m pip install -r requirements.txt
```

Verificar la instalación de Django:

```powershell
python -m django --version
```

La versión esperada es `6.1.3`.

### 4.3.1 Crear el archivo de configuración `.env`

Desde v2.0-EV4 la clave secreta y los datos de la base ya no están escritos en el código. Se leen del archivo `.env`, que no se sube a git. Hay que crearlo **antes** de ejecutar el proyecto o las pruebas:

```powershell
Copy-Item .env.example .env
```

Abre `.env` y cambia `DJANGO_SECRET_KEY` por una clave propia (el archivo explica cómo generarla). Con XAMPP, los valores de base de datos por defecto sirven tal cual. Si falta la clave, Django se detiene con el mensaje «Falta DJANGO_SECRET_KEY».

### 4.4 Preparar MariaDB

Iniciar el servicio de MariaDB desde XAMPP o desde el gestor correspondiente.

Abrir phpMyAdmin o un cliente SQL y ejecutar:

```sql
CREATE DATABASE IF NOT EXISTS db_quicklunch
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;
```

El proyecto utiliza la siguiente configuración local de desarrollo en `config/settings.py`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'db_quicklunch',
        'USER': 'root',
        'PASSWORD': '',
        'OPTIONS': {
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
        },
    }
}
```

Esta configuración corresponde a un entorno de desarrollo con el usuario local `root` sin contraseña. Si MariaDB utiliza otras credenciales, se deben ajustar los parámetros de conexión antes de ejecutar las migraciones.

No deben incorporarse contraseñas personales o de producción al repositorio.

### 4.5 Ejecutar las migraciones

Desde la terminal, con MariaDB funcionando:

```powershell
python manage.py migrate
```

Este comando crea las tablas necesarias del proyecto, incluyendo las entidades de Django y del módulo de reportabilidad.

### 4.6 Cargar datos ficticios

El repositorio incluye el archivo:

`QuickLunch_Datos_Masivos_COMPLETO.sql`

Para importar los datos:

1. Abrir phpMyAdmin.
2. Seleccionar la base de datos `db_quicklunch`.
3. Entrar a la sección **Importar**.
4. Seleccionar `QuickLunch_Datos_Masivos_COMPLETO.sql`.
5. Ejecutar la importación.

El script genera datos ficticios para probar el módulo, incluyendo:

- 20 trabajadores de demostración.
- 19 productos alimenticios.
- Pedidos confirmados y cancelados.
- Detalles de pedidos con cantidades.
- Registros distribuidos durante los últimos 90 días, considerando las condiciones del script.

El archivo está diseñado para ejecutarse después de las migraciones y evitar duplicar determinadas combinaciones de trabajador y fecha cuando se importa nuevamente.

**Importante:** los trabajadores generados por el SQL tienen contraseñas inutilizables. Se utilizan como datos para reportes, no como cuentas de acceso al dashboard.

### 4.7 Crear un administrador de demostración

Ejecutar:

```powershell
python manage.py createsuperuser --username admin_demo --email admin_demo@quicklunch.test
```

Cuando Django solicite una contraseña, utilizar para la demostración local:

`QuickLunchDemo2026!`

Confirmar la contraseña cuando sea solicitado.

**Credenciales ficticias de demostración:**

| Campo | Valor |
|---|---|
| Usuario | `admin_demo` |
| Contraseña | `QuickLunchDemo2026!` |
| Rol | Administrador (`is_staff=True`) |

Estas credenciales no vienen precargadas en el repositorio: deben crearse mediante el comando anterior.

Son exclusivamente para un entorno de evaluación local. No deben utilizarse en producción.

### 4.8 Iniciar el servidor

```powershell
python manage.py runserver
```

Abrir el navegador e ingresar a:

`http://127.0.0.1:8000/`

Iniciar sesión con la cuenta administrativa creada anteriormente.

## 5. Rutas principales

| Ruta | Funcionalidad |
|---|---|
| `/` | Inicio de sesión |
| `/salir/` | Cierre de sesión mediante POST |
| `/reportes/` | Panel administrativo |
| `/reportes/?vista=pedidos` | Panel con la sección de pedidos visible |
| `/reportes/exportar/` | Exportación CSV |
| `/reportes/auditoria/` | Historial de auditoría |

El acceso a las funciones administrativas requiere una sesión autenticada y el atributo `is_staff=True`.

## 6. Estructura principal del proyecto

| Carpeta o archivo | Responsabilidad |
|---|---|
| `config/` | Configuración general de Django y rutas principales |
| `usuarios/` | Rutas de autenticación y cierre de sesión |
| `reportes/models.py` | Modelos de datos |
| `reportes/forms.py` | Validación de los filtros |
| `reportes/views.py` | Consultas, indicadores, CSV y auditoría |
| `reportes/urls.py` | Rutas del módulo |
| `reportes/test_unitarias.py` | Pruebas unitarias (sin base de datos) |
| `reportes/test_integracion.py` | Pruebas de integración |
| `reportes/test_funcional.py` | Pruebas funcionales (flujos de usuario) |
| `reportes/test_seguridad.py` | Pruebas de seguridad |
| `.env.example` | Ejemplo de configuración (copiar a `.env`) |
| `templates/reportes/base_panel.html` | Plantilla común: menú con íconos y barra superior |
| `templates/` | Plantillas HTML (dashboard y auditoría extienden la base) |
| `static/` | CSS (paleta en `base.css`) y JavaScript (`graficos.js` dibuja los gráficos) |
| `QuickLunch_Datos_Masivos_COMPLETO.sql` | Datos ficticios |
| `requirements.txt` | Dependencias Python |

## 7. Pruebas automatizadas

El proyecto incluye **36 pruebas automatizadas** con `django.test`:

- **9 unitarias** (`reportes/test_unitarias.py`): prueban funciones y formularios por separado, con casos habituales, límites e inválidos.
- **12 de integración** (`reportes/test_integracion.py`): recorren las vistas completas con un cliente de prueba.
- **5 funcionales** (`reportes/test_funcional.py`): inicio y cierre de sesión, filtros combinados, consulta sin resultados y auditoría.
- **10 de seguridad** (`reportes/test_seguridad.py`): control de acceso, contraseñas con hash, inyección SQL, reglas de la base de datos y configuración secreta.

Para ejecutarlas todas:

```powershell
python manage.py test reportes --verbosity 2
```

O por separado:

```powershell
python manage.py test reportes.test_unitarias --verbosity 2
python manage.py test reportes.test_integracion --verbosity 2
python manage.py test reportes.test_funcional --verbosity 2
python manage.py test reportes.test_seguridad --verbosity 2
```

La matriz completa (ID, categoría, requisito y comando de cada prueba) está en `docs/pruebas.md`.

**Pruebas unitarias**

- `_celda_segura_csv`: el texto normal no cambia; los valores que empiezan con `=`, `+`, `-` o `@` (también con espacios antes) reciben un apóstrofo.
- `_solo_administracion`: un usuario `is_staff` continúa; uno sin `is_staff` provoca `PermissionDenied`.
- `FiltroPedidosForm`: acepta filtros vacíos y válidos; rechaza fecha con otro formato, estado desconocido y trabajador de más de 100 caracteres.

**Pruebas de integración**

- **Filtros y porciones:** los filtros seleccionan los pedidos correspondientes y los cancelados no suman porciones confirmadas.
- **Exportación CSV:** el archivo exportado respeta el filtro y contiene los registros esperados.
- **Control de acceso:** un usuario autenticado sin permisos administrativos recibe HTTP 403 en dashboard, exportación y auditoría.
- **Auditoría:** las consultas y exportaciones generan registros en `Historial`.
- **Filtros inválidos:** la exportación responde HTTP 400 y no registra la exportación.
- **Sin sesión:** el dashboard redirige al inicio de sesión.
- **Datos por día del gráfico:** un día con un pedido confirmado y uno cancelado se resume bien; sin porciones confirmadas la barra mide 0 (sin dividir por cero).
- **Productos y actividad:** el producto más pedido vale 100 en `pct`, y la actividad reciente muestra solo lo anterior a la consulta actual.
- **Porcentaje de confirmados:** vale 50 con un pedido confirmado y uno cancelado, y 0 cuando no hay pedidos (sin dividir por cero).

**Pruebas funcionales y de seguridad**

- Un inicio de sesión correcto lleva al panel; con clave incorrecta no se abre sesión; cerrar sesión solo funciona por POST.
- Un trabajador recibe 403 y su intento queda registrado en la auditoría con el tipo «Acceso denegado».
- La contraseña se guarda con hash, un texto como `' OR '1'='1` en un filtro se trata como texto, y un precio negativo se rechaza en la base de datos.
- La clave secreta se lee del entorno; sin ella y sin `DJANGO_DEBUG=True` el proyecto no arranca.

Django utiliza una base de datos de prueba independiente durante la ejecución. El usuario de MariaDB debe disponer de permisos suficientes para crearla y eliminarla.

En una ejecución correcta se espera un resultado equivalente a:

```text
Ran 36 tests in ...
OK
```

También se puede verificar la configuración general mediante:

```powershell
python manage.py check
```

## 8. Verificación manual del funcionamiento

Después de instalar el proyecto y cargar los datos, se recomienda comprobar:

1. Iniciar sesión con `admin_demo`.
2. Ingresar al dashboard y comprobar que aparecen los indicadores.
3. Abrir la sección Pedidos y filtrar por fecha, estado o trabajador.
4. Comprobar que los resultados coinciden con los filtros utilizados.
5. Exportar un CSV y comparar sus registros con la tabla.
6. Abrir Auditoría y verificar las consultas y exportaciones registradas.
7. Cerrar sesión y comprobar que el panel requiere autenticación para acceder nuevamente.

## 9. Seguridad y limitaciones

El módulo utiliza autenticación y sesiones de Django, protección CSRF, validación de formularios, consultas mediante ORM y comprobación de permisos administrativos.

Desde v2.0-EV4 la clave secreta, `DEBUG`, `ALLOWED_HOSTS` y los datos de la base se leen del archivo `.env` (ver `.env.example`), y los intentos de acceso sin permiso quedan registrados en la auditoría.

La exportación CSV incluye un tratamiento de valores que podrían interpretarse como fórmulas en aplicaciones de hojas de cálculo.

El proyecto está preparado como **prototipo académico local**, no como sistema listo para producción.

Antes de utilizarlo en un entorno público sería necesario, entre otras medidas, utilizar HTTPS, gestionar adecuadamente los permisos y preparar respaldos de la base de datos.

Todos los datos incluidos para la demostración son ficticios.

## 10. Entrega académica

La versión correspondiente a la Evaluación Sumativa N.º 3 se identifica como **v1.0-EV3** y se conserva sin cambios en la etiqueta de Git `v1.0-EV3`.

La versión correspondiente a la Evaluación Sumativa N.º 4 se identifica como:

**v2.0-EV4**

Cambios de la versión v2.0-EV4 respecto de v1.0-EV3:

- Se documentó el código fuente según el manual de documentación de código en Python (convenciones PEP 8 y PEP 257, docstrings estilo Google): docstrings de módulos, clases, funciones y métodos; anotaciones de tipo; contratos con `Args`, `Returns` y `Raises`; y comentarios que explican decisiones.
- Los números fijos de `reportes/views.py` pasaron a constantes con nombre (`CANTIDAD_TOP_PRODUCTOS`, `DIAS_EN_GRAFICO`, `ALTO_MAXIMO_BARRA_PX`, `LIMITE_REGISTROS_AUDITORIA`, `PREFIJOS_FORMULA_CSV`).
- **Mejora técnica 1 (seguridad y trazabilidad, perfectiva):** los intentos de acceso sin permiso (HTTP 403) ahora se guardan en `Historial` con la acción `acceso_denegado` y la ruta pedida (`_solo_administracion`, migración `0002_accion_acceso_denegado`). Antes solo se devolvía el error y no quedaba rastro. Evidencia: `test_acceso_denegado_queda_en_la_auditoria` y `test_auditoria_muestra_los_accesos_denegados` fallan con el código de v1.0-EV3 y aprueban en v2.0-EV4.
- **Mejora técnica 2 (seguridad, correctiva):** la clave secreta, `DEBUG`, `ALLOWED_HOSTS` y los datos de la base salieron de `config/settings.py` y se leen de `.env`. Antes la clave estaba escrita en el código y `DEBUG` siempre era verdadero. Evidencia: las pruebas de `ConfiguracionSecretaTests` fallan con el `settings.py` anterior y aprueban con el nuevo.
- Se agregaron pruebas unitarias, de integración, funcionales y de seguridad (de 4 a 36 pruebas).
- Nuevo diseño del panel (estilo de analítica oscura con turquesa): menú lateral con íconos, barra superior con el usuario, tarjetas de indicadores con íconos y mini gráficos, gráfico de líneas de pedidos confirmados y cancelados por día, barras de porciones por día, ranking de productos con barras, dona de confirmados contra cancelados y tarjeta de actividad reciente. Funciona en tema claro y oscuro; todos los colores se definen como variables al inicio de `static/css/base.css`.
- Las pantallas comparten la plantilla `base_panel.html` (menú y barra superior), y los gráficos se dibujan con JavaScript propio, sin librerías externas.
- El dashboard entrega datos nuevos para el diseño: resumen por día (`grafico`), `pct_cancelados`, `pct` de cada producto del ranking y `actividad`.
- El menú lateral queda fijo en pantalla (el botón «Cerrar sesión» siempre se ve) y la tabla de pedidos ya no ensancha la página en el celular.
- La tipografía usa las fuentes del sistema (Segoe UI en Windows), por lo que ya no depende de internet.
- El dashboard entrega `pct_confirmados` (porcentaje de pedidos confirmados) para el gráfico de dona. No cambió ninguna otra regla de negocio del módulo.

La entrega debe incluir el código fuente, migraciones, dependencias, datos de prueba, informe técnico, bitácora de contribuciones y declaración de uso de inteligencia artificial.

**Repositorio:** https://github.com/Jorge-Gonzalez2/ModuloAdministracion

El desarrollo se realiza con fines educativos para la asignatura Ingeniería de Software.