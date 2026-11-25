-- ================================================================
-- QUICKLUNCH - CARGA MASIVA COMPLETA PARA MAR IADB / PHPMYADMIN
-- Para entorno local de desarrollo, NO para produccion.
-- Ejecutar despues de python manage.py migrate, en db_quicklunch.
-- No elimina ni modifica registros existentes.
-- Al ejecutarlo otra vez, no duplica trabajador + fecha.
-- ================================================================
SET NAMES utf8mb4;
USE db_quicklunch;

-- 1. Preparacion de tablas temporales (no son tablas de Django).
DROP TEMPORARY TABLE IF EXISTS ql_seed_pendientes;
DROP TEMPORARY TABLE IF EXISTS ql_seed_fechas;
DROP TEMPORARY TABLE IF EXISTS ql_seed_digitos;
DROP TEMPORARY TABLE IF EXISTS ql_seed_productos;
DROP TEMPORARY TABLE IF EXISTS ql_seed_usuarios;

CREATE TEMPORARY TABLE ql_seed_usuarios (
    username VARCHAR(150) NOT NULL PRIMARY KEY,
    nombre VARCHAR(150) NOT NULL,
    apellido VARCHAR(150) NOT NULL,
    email VARCHAR(254) NOT NULL
);

INSERT INTO ql_seed_usuarios (username, nombre, apellido, email) VALUES
('ql_demo_ana', 'Ana', 'Perez', 'ana@quicklunch.test'),
('ql_demo_juan', 'Juan', 'Rojas', 'juan@quicklunch.test'),
('ql_demo_maria', 'Maria', 'Torres', 'maria@quicklunch.test'),
('ql_demo_pedro', 'Pedro', 'Soto', 'pedro@quicklunch.test'),
('ql_demo_carla', 'Carla', 'Muñoz', 'carla@quicklunch.test'),
('ql_demo_diego', 'Diego', 'Araya', 'diego@quicklunch.test'),
('ql_demo_sofia', 'Sofía', 'González', 'sofia@quicklunch.test'),
('ql_demo_matias', 'Matías', 'Vargas', 'matias@quicklunch.test'),
('ql_demo_camila', 'Camila', 'Herrera', 'camila@quicklunch.test'),
('ql_demo_felipe', 'Felipe', 'Castro', 'felipe@quicklunch.test'),
('ql_demo_valentina', 'Valentina', 'Morales', 'valentina@quicklunch.test'),
('ql_demo_nicolas', 'Nicolás', 'Sepúlveda', 'nicolas@quicklunch.test'),
('ql_demo_francisca', 'Francisca', 'Contreras', 'francisca@quicklunch.test'),
('ql_demo_ignacio', 'Ignacio', 'Fuentes', 'ignacio@quicklunch.test'),
('ql_demo_paula', 'Paula', 'Navarro', 'paula@quicklunch.test'),
('ql_demo_tomas', 'Tomás', 'Salinas', 'tomas@quicklunch.test'),
('ql_demo_daniela', 'Daniela', 'Reyes', 'daniela@quicklunch.test'),
('ql_demo_sebastian', 'Sebastián', 'Medina', 'sebastian@quicklunch.test'),
('ql_demo_constanza', 'Constanza', 'Pizarro', 'constanza@quicklunch.test'),
('ql_demo_cristobal', 'Cristóbal', 'Flores', 'cristobal@quicklunch.test');

-- Hay 11 platos principales y 8 acompanamientos (19 productos).
-- Todos son alimentos, por lo que las cantidades representan porciones.
CREATE TEMPORARY TABLE ql_seed_productos (
    nombre VARCHAR(100) NOT NULL PRIMARY KEY,
    precio DECIMAL(10,2) NOT NULL,
    grupo VARCHAR(20) NOT NULL,
    posicion INT NOT NULL
);

INSERT INTO ql_seed_productos (nombre, precio, grupo, posicion) VALUES
('Pollo al horno', 4500.00, 'principal', 0),
('Lasana', 4800.00, 'principal', 1),
('Pasta', 4200.00, 'principal', 2),
('Arroz con pollo', 4600.00, 'principal', 3),
('Charquicán', 4700.00, 'principal', 4),
('Cazuela de vacuno', 5200.00, 'principal', 5),
('Pescado al horno', 5300.00, 'principal', 6),
('Pastel de choclo', 5100.00, 'principal', 7),
('Porotos con riendas', 4300.00, 'principal', 8),
('Lentejas con arroz', 4100.00, 'principal', 9),
('Tortilla de verduras', 4200.00, 'principal', 10),
('Ensalada mixta', 3500.00, 'acompanamiento', 0),
('Sopa del día', 1800.00, 'acompanamiento', 1),
('Ensalada pequeña', 1600.00, 'acompanamiento', 2),
('Puré de papas', 1500.00, 'acompanamiento', 3),
('Papas cocidas', 1400.00, 'acompanamiento', 4),
('Arroz blanco', 1400.00, 'acompanamiento', 5),
('Ensalada de tomate', 1700.00, 'acompanamiento', 6),
('Fruta de estación', 1200.00, 'acompanamiento', 7);

CREATE TEMPORARY TABLE ql_seed_digitos (n INT NOT NULL PRIMARY KEY);
INSERT INTO ql_seed_digitos (n) VALUES
(0),(1),(2),(3),(4),(5),(6),(7),(8),(9);

CREATE TEMPORARY TABLE ql_seed_fechas (fecha DATE NOT NULL PRIMARY KEY);

-- Los ultimos 90 dias, con fecha de hoy incluida; solo lunes-viernes.
-- Se excluyen dos feriados chilenos del periodo de ejemplo de 2026.
INSERT INTO ql_seed_fechas (fecha)
SELECT dias.fecha
FROM (
    SELECT DATE_SUB(CURDATE(), INTERVAL (decenas.n * 10 + unidades.n) DAY) AS fecha
    FROM ql_seed_digitos AS decenas
    CROSS JOIN ql_seed_digitos AS unidades
    WHERE (decenas.n * 10 + unidades.n) < 90
) AS dias
WHERE WEEKDAY(dias.fecha) BETWEEN 0 AND 4
  AND dias.fecha NOT IN ('2026-09-18', '2026-10-12');

-- 2. A partir de aqui se escribe en tablas REALES de Django.
START TRANSACTION;

-- Insertar SOLO usuarios faltantes. Password '!' = inutilizable.
INSERT INTO auth_user
    (password, last_login, is_superuser, username, first_name, last_name,
     email, is_staff, is_active, date_joined)
SELECT '!', NULL, 0, s.username, s.nombre, s.apellido,
       s.email, 0, 1, UTC_TIMESTAMP()
FROM ql_seed_usuarios AS s
LEFT JOIN auth_user AS u ON u.username = s.username
WHERE u.id IS NULL;

-- Insertar SOLO productos faltantes; no alterar precios existentes.
INSERT INTO reportes_producto (nombre, precio, activo)
SELECT s.nombre, s.precio, 1
FROM ql_seed_productos AS s
LEFT JOIN reportes_producto AS p ON p.nombre = s.nombre
WHERE p.id IS NULL;

-- Guardar las combinaciones trabajador/fecha que aun no tienen pedido.
-- Aproximadamente 12% de ausencias y 12% de cancelaciones.
CREATE TEMPORARY TABLE ql_seed_pendientes (
    usuario_id INT NOT NULL,
    fecha_servicio DATE NOT NULL,
    fecha_hora_creacion DATETIME NOT NULL,
    estado VARCHAR(20) NOT NULL,
    PRIMARY KEY (usuario_id, fecha_servicio)
);

INSERT INTO ql_seed_pendientes
    (usuario_id, fecha_servicio, fecha_hora_creacion, estado)
SELECT u.id,
       f.fecha,
       DATE_ADD(TIMESTAMP(f.fecha, '11:30:00'),
                INTERVAL MOD(u.id * 17 + TO_DAYS(f.fecha), 120) MINUTE),
       CASE WHEN MOD(u.id * 7 + TO_DAYS(f.fecha) * 11, 25) < 3
            THEN 'cancelado' ELSE 'confirmado' END
FROM ql_seed_usuarios AS s
JOIN auth_user AS u ON u.username = s.username
CROSS JOIN ql_seed_fechas AS f
LEFT JOIN reportes_pedido AS existente
       ON existente.usuario_id = u.id
      AND existente.fecha_servicio = f.fecha
WHERE existente.id IS NULL
  AND MOD(u.id * 13 + TO_DAYS(f.fecha) * 7, 17) NOT IN (0, 1);

-- Crear pedidos REALES con fechas historicas coherentes.
INSERT INTO reportes_pedido
    (usuario_id, fecha_servicio, fecha_hora_creacion, estado)
SELECT usuario_id, fecha_servicio, fecha_hora_creacion, estado
FROM ql_seed_pendientes
ORDER BY fecha_servicio, usuario_id;

-- Cada nuevo pedido obtiene un plato principal (cantidad 1 o 2).
INSERT INTO reportes_detallepedido (pedido_id, producto_id, cantidad)
SELECT p.id,
       producto.id,
       CASE WHEN MOD(n.usuario_id * 11 + TO_DAYS(n.fecha_servicio), 9) = 0
            THEN 2 ELSE 1 END
FROM ql_seed_pendientes AS n
JOIN reportes_pedido AS p
  ON p.usuario_id = n.usuario_id AND p.fecha_servicio = n.fecha_servicio
JOIN ql_seed_productos AS catalogo
  ON catalogo.grupo = 'principal'
 AND catalogo.posicion = MOD(n.usuario_id + TO_DAYS(n.fecha_servicio), 11)
JOIN reportes_producto AS producto ON producto.nombre = catalogo.nombre;

-- Aproximadamente la mitad suma un acompanamiento diferente.
INSERT INTO reportes_detallepedido (pedido_id, producto_id, cantidad)
SELECT p.id, producto.id, 1
FROM ql_seed_pendientes AS n
JOIN reportes_pedido AS p
  ON p.usuario_id = n.usuario_id AND p.fecha_servicio = n.fecha_servicio
JOIN ql_seed_productos AS catalogo
  ON catalogo.grupo = 'acompanamiento'
 AND catalogo.posicion = MOD(n.usuario_id * 3 + TO_DAYS(n.fecha_servicio), 8)
JOIN reportes_producto AS producto ON producto.nombre = catalogo.nombre
WHERE MOD(n.usuario_id + TO_DAYS(n.fecha_servicio) * 5, 4) IN (0, 1);

COMMIT;

-- 3. COMPROBACION: estas consultas DEBEN mostrar bastantes pedidos.
SELECT COUNT(*) AS pedidos_agregados_esta_ejecucion
FROM ql_seed_pendientes;

SELECT
    (SELECT COUNT(*) FROM auth_user WHERE LEFT(username, 8) = 'ql_demo_') AS trabajadores_demo,
    (SELECT COUNT(*) FROM reportes_producto) AS productos,
    (SELECT COUNT(*) FROM reportes_pedido) AS pedidos_totales,
    (SELECT COUNT(*) FROM reportes_detallepedido) AS detalles_totales;

SELECT MIN(fecha_servicio) AS fecha_mas_antigua,
       MAX(fecha_servicio) AS fecha_mas_reciente,
       COUNT(*) AS pedidos_totales
FROM reportes_pedido;

SELECT p.fecha_servicio,
       COUNT(DISTINCT p.id) AS pedidos,
       COUNT(DISTINCT CASE WHEN p.estado = 'confirmado' THEN p.id END) AS confirmados,
       COUNT(DISTINCT CASE WHEN p.estado = 'cancelado' THEN p.id END) AS cancelados,
       COALESCE(SUM(CASE WHEN p.estado = 'confirmado' THEN d.cantidad ELSE 0 END), 0)
           AS porciones_confirmadas
FROM reportes_pedido AS p
LEFT JOIN reportes_detallepedido AS d ON d.pedido_id = p.id
GROUP BY p.fecha_servicio
ORDER BY p.fecha_servicio DESC
LIMIT 14;

SELECT p.id, u.username, p.fecha_servicio, p.estado,
       pr.nombre AS producto, d.cantidad
FROM reportes_pedido AS p
JOIN auth_user AS u ON u.id = p.usuario_id
JOIN reportes_detallepedido AS d ON d.pedido_id = p.id
JOIN reportes_producto AS pr ON pr.id = d.producto_id
ORDER BY p.fecha_servicio DESC, p.id DESC
LIMIT 20;
