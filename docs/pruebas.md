# Matriz de pruebas automatizadas (v2.0-EV4)

Todas usan datos y cuentas ficticias y se ejecutan con
`python manage.py test reportes --verbosity 2` (resultado esperado: 36 pruebas, OK).
Cada prueba se cuenta una sola vez, en su categoría principal.

| ID | Categoría | Requisito / escenario | Prueba (archivo > nombre) | Esperado |
|---|---|---|---|---|
| U01-U03 | Unitaria | CSV seguro contra fórmulas | `test_unitarias` > `CeldaSeguraCsvTests` | Texto normal igual; `=+-@` con apóstrofo; límite con espacios |
| U04-U05 | Unitaria | Permiso de Administración | `test_unitarias` > `SoloAdministracionTests` | Staff pasa; sin staff lanza `PermissionDenied` y deja registro |
| U06-U09 | Unitaria | Validación de filtros (válidos, inválidos, límite) | `test_unitarias` > `FiltroPedidosFormTests` | Acepta válidos; rechaza fecha, estado y texto largo |
| I01-I04 | Integración | Dashboard, porciones, dona, gráfico | `test_integracion` (porcentajes, gráfico, top) | Cifras correctas; sin división por cero |
| I05-I08 | Integración | CSV y auditoría | `test_integracion` (CSV, auditoría, actividad) | CSV coherente con filtros; consulta y exportación registradas |
| F01 | Funcional | Inicio de sesión válido | `test_funcional` > `test_inicio_de_sesion_valido...` | Redirige al panel |
| F02 | Funcional | Cierre de sesión | `test_funcional` > `test_cierre_de_sesion...` | El panel vuelve a pedir login |
| F03 | Funcional | Filtros combinados | `test_funcional` > `test_filtros_combinados...` | Un solo pedido (Ana, día 24) |
| F04 | Funcional | Consulta vacía | `test_funcional` > `test_consulta_sin_resultados...` | Total 0 y sin error |
| F05 | Funcional | Auditoría visible | `test_funcional` > `test_auditoria_muestra...` | Muestra "Acceso denegado" |
| S01 | Seguridad | Credenciales inválidas | `test_seguridad` > `test_credenciales_invalidas...` | No abre sesión |
| S02 | Seguridad | Rol insuficiente + trazabilidad (A01, A09) | `test_seguridad` > `test_acceso_denegado_queda...` | 403 y registro en `Historial` |
| S03 | Seguridad | Sin sesión | `test_integracion` > `test_dashboard_sin_sesion...` | Redirige al login |
| S04 | Seguridad | Contraseña con hash | `test_seguridad` > `test_contrasena_se_guarda...` | No está en texto plano |
| S05 | Seguridad | Inyección SQL en filtro (A03) | `test_seguridad` > `test_filtro_con_inyeccion...` | Se trata como texto; total 0 |
| S06 | Seguridad | Validación fuera de interfaz | `test_seguridad` > `test_precio_negativo...` | La base rechaza el precio |
| S07 | Seguridad | Secretos fuera del código (A02, ISO 27002 8.28) | `test_seguridad` > `ConfiguracionSecretaTests` | La clave viene del entorno |
| R01 | Regresión | Filtros y porciones de EV3 | `test_integracion` > `test_filtros_y_porciones...` | Sin cambios respecto de EV3 |
| R02 | Regresión | CSV de EV3 | `test_integracion` > `test_csv_respeta_filtros...` | Sin cambios respecto de EV3 |
| R03 | Regresión | 403 para trabajadores | `test_integracion` > `test_acceso_denegado_sin_rol...` | Sigue en 403 |
| R04 | Regresión | Filtros inválidos en CSV | `test_integracion` > `test_csv_rechaza_filtros...` | Sigue en 400 |

Las pruebas de la mejora (S02, S07 y F05) fallan con el código de v1.0-EV3 y
aprueban con v2.0-EV4: ese es el antes y después de la mejora técnica.
