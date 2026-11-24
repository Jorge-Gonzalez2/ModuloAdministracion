-- QuickLunch - Modulo D: Administracion y Reportabilidad
-- Datos ficticios para un entorno LOCAL de desarrollo.
-- Ejecutar UNA SOLA VEZ en phpMyAdmin, despues de `python manage.py migrate`.
-- Los usuarios de demostracion tienen contrasenas inutilizables ('!'):
-- sirven para asociar pedidos, pero NO pueden iniciar sesion.
-- Conserve su superusuario Django existente para acceder al dashboard.
-- Las fechas de servicio son HOY y AYER segun MariaDB.

USE db_quicklunch;
START TRANSACTION;

-- 1. Trabajadores ficticios (modelo User predeterminado de Django)
INSERT INTO auth_user
    (password, last_login, is_superuser, username, first_name, last_name,
     email, is_staff, is_active, date_joined)
VALUES
    ('!', NULL, 0, 'ql_demo_ana',   'Ana',   'Perez',   'ana@quicklunch.test',   0, 1, UTC_TIMESTAMP()),
    ('!', NULL, 0, 'ql_demo_juan',  'Juan',  'Rojas',   'juan@quicklunch.test',  0, 1, UTC_TIMESTAMP()),
    ('!', NULL, 0, 'ql_demo_maria', 'Maria', 'Torres',  'maria@quicklunch.test', 0, 1, UTC_TIMESTAMP()),
    ('!', NULL, 0, 'ql_demo_pedro', 'Pedro', 'Soto',    'pedro@quicklunch.test', 0, 1, UTC_TIMESTAMP());

-- 2. Productos ficticios
INSERT INTO reportes_producto (nombre, precio, activo)
VALUES
    ('Pollo al horno', 4500.00, 1),
    ('Lasana',         4800.00, 1),
    ('Ensalada mixta', 3500.00, 1),
    ('Pasta',          4200.00, 1);

-- 3. Pedidos de HOY
INSERT INTO reportes_pedido (usuario_id, fecha_servicio, fecha_hora_creacion, estado)
VALUES ((SELECT id FROM auth_user WHERE username = 'ql_demo_ana'), CURDATE(), UTC_TIMESTAMP(), 'confirmado');
SET @pedido_1 = LAST_INSERT_ID();

INSERT INTO reportes_pedido (usuario_id, fecha_servicio, fecha_hora_creacion, estado)
VALUES ((SELECT id FROM auth_user WHERE username = 'ql_demo_juan'), CURDATE(), UTC_TIMESTAMP(), 'confirmado');
SET @pedido_2 = LAST_INSERT_ID();

INSERT INTO reportes_pedido (usuario_id, fecha_servicio, fecha_hora_creacion, estado)
VALUES ((SELECT id FROM auth_user WHERE username = 'ql_demo_maria'), CURDATE(), UTC_TIMESTAMP(), 'cancelado');
SET @pedido_3 = LAST_INSERT_ID();

INSERT INTO reportes_pedido (usuario_id, fecha_servicio, fecha_hora_creacion, estado)
VALUES ((SELECT id FROM auth_user WHERE username = 'ql_demo_pedro'), CURDATE(), UTC_TIMESTAMP(), 'confirmado');
SET @pedido_4 = LAST_INSERT_ID();

-- 4. Pedidos de AYER
INSERT INTO reportes_pedido (usuario_id, fecha_servicio, fecha_hora_creacion, estado)
VALUES ((SELECT id FROM auth_user WHERE username = 'ql_demo_ana'), DATE_SUB(CURDATE(), INTERVAL 1 DAY), UTC_TIMESTAMP(), 'confirmado');
SET @pedido_5 = LAST_INSERT_ID();

INSERT INTO reportes_pedido (usuario_id, fecha_servicio, fecha_hora_creacion, estado)
VALUES ((SELECT id FROM auth_user WHERE username = 'ql_demo_juan'), DATE_SUB(CURDATE(), INTERVAL 1 DAY), UTC_TIMESTAMP(), 'cancelado');
SET @pedido_6 = LAST_INSERT_ID();

INSERT INTO reportes_pedido (usuario_id, fecha_servicio, fecha_hora_creacion, estado)
VALUES ((SELECT id FROM auth_user WHERE username = 'ql_demo_maria'), DATE_SUB(CURDATE(), INTERVAL 1 DAY), UTC_TIMESTAMP(), 'confirmado');
SET @pedido_7 = LAST_INSERT_ID();

INSERT INTO reportes_pedido (usuario_id, fecha_servicio, fecha_hora_creacion, estado)
VALUES ((SELECT id FROM auth_user WHERE username = 'ql_demo_pedro'), DATE_SUB(CURDATE(), INTERVAL 1 DAY), UTC_TIMESTAMP(), 'confirmado');
SET @pedido_8 = LAST_INSERT_ID();

-- 5. Detalles y cantidades (los cancelados se conservan, pero no se suman a produccion)
INSERT INTO reportes_detallepedido (pedido_id, producto_id, cantidad)
VALUES
    (@pedido_1, (SELECT id FROM reportes_producto WHERE nombre = 'Pollo al horno'), 2),
    (@pedido_1, (SELECT id FROM reportes_producto WHERE nombre = 'Ensalada mixta'), 1),
    (@pedido_2, (SELECT id FROM reportes_producto WHERE nombre = 'Pasta'), 1),
    (@pedido_3, (SELECT id FROM reportes_producto WHERE nombre = 'Lasana'), 2),
    (@pedido_4, (SELECT id FROM reportes_producto WHERE nombre = 'Ensalada mixta'), 3),
    (@pedido_5, (SELECT id FROM reportes_producto WHERE nombre = 'Pollo al horno'), 1),
    (@pedido_6, (SELECT id FROM reportes_producto WHERE nombre = 'Pasta'), 1),
    (@pedido_7, (SELECT id FROM reportes_producto WHERE nombre = 'Lasana'), 1),
    (@pedido_8, (SELECT id FROM reportes_producto WHERE nombre = 'Pollo al horno'), 2);

-- 6. Historial ficticio, solo si existe un superusuario Django
INSERT INTO reportes_historial (usuario_id, entidad, accion, fecha_hora, detalle)
SELECT id, 'Pedido', 'consulta', UTC_TIMESTAMP(), 'Consulta de reporte (dato ficticio)'
FROM auth_user WHERE is_superuser = 1 ORDER BY id LIMIT 1;

INSERT INTO reportes_historial (usuario_id, entidad, accion, fecha_hora, detalle)
SELECT id, 'Pedido', 'exportacion', UTC_TIMESTAMP(), 'Exportacion CSV (dato ficticio)'
FROM auth_user WHERE is_superuser = 1 ORDER BY id LIMIT 1;

COMMIT;

-- 7. Ver pedidos cargados
SELECT p.id, u.username AS trabajador, p.fecha_servicio, p.estado,
       pr.nombre AS producto, d.cantidad
FROM reportes_pedido AS p
JOIN auth_user AS u ON u.id = p.usuario_id
JOIN reportes_detallepedido AS d ON d.pedido_id = p.id
JOIN reportes_producto AS pr ON pr.id = d.producto_id
WHERE u.username LIKE 'ql_demo_%'
ORDER BY p.fecha_servicio DESC, p.id, pr.nombre;

-- 8. Indicadores de HOY. Se esperan 4 pedidos, 3 confirmados,
-- 1 cancelado y 7 porciones confirmadas.
SELECT
    COUNT(DISTINCT p.id) AS total_pedidos,
    COUNT(DISTINCT CASE WHEN p.estado = 'confirmado' THEN p.id END) AS confirmados,
    COUNT(DISTINCT CASE WHEN p.estado = 'cancelado' THEN p.id END) AS cancelados,
    COALESCE(SUM(CASE WHEN p.estado = 'confirmado' THEN d.cantidad ELSE 0 END), 0)
        AS porciones_confirmadas
FROM reportes_pedido p
LEFT JOIN reportes_detallepedido d ON d.pedido_id = p.id
WHERE p.fecha_servicio = CURDATE();
