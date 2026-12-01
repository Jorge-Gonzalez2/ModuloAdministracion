# QuickLunch — Administración y Reportabilidad

**Versión de entrega:** v1.0-EV3  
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
- Visualización de productos más solicitados y pedidos por día.
- Exportación CSV que respeta los filtros aplicados.
- Auditoría de consultas y exportaciones.
- Persistencia mediante MariaDB.
- Pruebas automatizadas de integración.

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
| `reportes/test_integracion.py` | Pruebas automatizadas |
| `templates/` | Plantillas HTML |
| `static/` | CSS y JavaScript |
| `QuickLunch_Datos_Masivos_COMPLETO.sql` | Datos ficticios |
| `requirements.txt` | Dependencias Python |

## 7. Pruebas automatizadas

El proyecto incluye cuatro pruebas de integración desarrolladas con `django.test.TestCase`.

Para ejecutarlas:

```powershell
python manage.py test reportes.test_integracion --verbosity 2
```

Las pruebas verifican:

**Prueba 1 — Filtros y porciones:** comprueba que los filtros seleccionen los pedidos correspondientes y que los cancelados no sumen porciones confirmadas.

**Prueba 2 — Exportación CSV:** verifica que el archivo exportado respete el filtro y contenga los registros esperados.

**Prueba 3 — Control de acceso:** comprueba que un usuario autenticado sin permisos administrativos reciba HTTP 403 al intentar consultar el dashboard, exportar CSV o revisar auditoría.

**Prueba 4 — Auditoría:** verifica que las consultas y exportaciones generen registros en `Historial`.

Django utiliza una base de datos de prueba independiente durante la ejecución. El usuario de MariaDB debe disponer de permisos suficientes para crearla y eliminarla.

En una ejecución correcta se espera un resultado equivalente a:

```text
Ran 4 tests in ...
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

La exportación CSV incluye un tratamiento de valores que podrían interpretarse como fórmulas en aplicaciones de hojas de cálculo.

El proyecto está preparado como **prototipo académico local**, no como sistema listo para producción.

Antes de utilizarlo en un entorno público sería necesario, entre otras medidas, externalizar los secretos de configuración, desactivar `DEBUG`, configurar `ALLOWED_HOSTS`, utilizar HTTPS, gestionar adecuadamente los permisos y preparar respaldos de la base de datos.

Todos los datos incluidos para la demostración son ficticios.

## 10. Entrega académica

La versión correspondiente a la Evaluación Sumativa N.º 3 se identifica como:

**v1.0-EV3**

La entrega debe incluir el código fuente, migraciones, dependencias, datos de prueba, informe técnico, bitácora de contribuciones y declaración de uso de inteligencia artificial.

**Repositorio:** https://github.com/Jorge-Gonzalez2/ModuloAdministracion

El desarrollo se realiza con fines educativos para la asignatura Ingeniería de Software.