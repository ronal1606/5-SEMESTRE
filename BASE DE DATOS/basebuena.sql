
-- Crear la base de datos
CREATE DATABASE BDPROYFERRETERIA;

SELECT pid, usename, client_addr, application_name
FROM pg_stat_activity
WHERE datname = 'db_ferreteria';

-- ===================== TABLAS =====================

CREATE TABLE CARGO (
    idcargo SERIAL PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL
);

CREATE TABLE EMPLEADO (
    idempleado SERIAL PRIMARY KEY,
    dni CHAR(8) NOT NULL,
    nombre VARCHAR(150) NOT NULL,
    telefono CHAR(11) NOT NULL,
    sexo CHAR(1) NOT NULL,
    direccion VARCHAR(100) NOT NULL,
    fecha_ingreso DATE NOT NULL,
    salario DECIMAL(7,2) NOT NULL,
    idcargo INT NOT NULL REFERENCES CARGO(idcargo),
    clave CHAR(10) NOT NULL
);

CREATE TABLE CLIENTE (
    idcliente SERIAL PRIMARY KEY,
    dni CHAR(8) NOT NULL,
    nombre VARCHAR(150) NOT NULL,
    telefono CHAR(11) NOT NULL,
    sexo CHAR(1) NOT NULL,
    fecha_naci DATE NOT NULL,
    direccion VARCHAR(100) NOT NULL
);

CREATE TABLE VENTA (
    numventa CHAR(4) PRIMARY KEY,
    fecha DATE NOT NULL,
    idempleado INT NOT NULL REFERENCES EMPLEADO(idempleado),
    idcliente INT NOT NULL REFERENCES CLIENTE(idcliente)
);

CREATE TABLE CATEGORIA (
    idcategoria SERIAL PRIMARY KEY,
    nombre VARCHAR(200) NOT NULL,
    descripcion VARCHAR(100) NOT NULL
);

CREATE TABLE MARCA (
    idmarca SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL
);

CREATE TABLE PRODUCTO (
    idproducto SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    costo DECIMAL(16,2) NOT NULL,
    preciounit DECIMAL(6,2) NOT NULL,
    stock INT NOT NULL,
    fecha_venci DATE NOT NULL,
    idmarca INT NOT NULL REFERENCES MARCA(idmarca),
    idcategoria INT NOT NULL REFERENCES CATEGORIA(idcategoria)
);

CREATE TABLE DETALLE_VENTA (
    idventa CHAR(4) NOT NULL REFERENCES VENTA(numventa),
    idproducto INT NOT NULL REFERENCES PRODUCTO(idproducto),
    cantidad INT NOT NULL,
    precio DECIMAL(7,2) NOT NULL,
    PRIMARY KEY (idventa, idproducto)
);

-- ===================== DATOS =====================

INSERT INTO CARGO (nombre) VALUES
('Administrador'),('Vendedor'),('Cajero'),('Almacenero'),('Supervisor');

INSERT INTO EMPLEADO (dni, nombre, telefono, sexo, direccion, fecha_ingreso, salario, idcargo, clave) VALUES
('63289575', 'Cristian Olivera Chavez', '954306632', 'M', 'Patibamba baja', '2024-07-08', 2000.00, 1, '123'),
('87654321', 'Maria Lopez', '987654322', 'F', 'Calle Comercio 456', '2023-02-20', 1600.00, 2, 'clave456'),
('11223344', 'Carlos Garcia', '987654323', 'M', 'Jr. Equipos 789', '2023-03-10', 1700.00, 3, 'clave789'),
('44332211', 'Ana Martinez', '987654324', 'F', 'Psj. Herramientas 101', '2023-04-25', 1800.00, 4, 'clave101'),
('99887766', 'Luis Rodriguez', '987654325', 'M', 'Av. Ferreteria 202', '2023-05-05', 1900.00, 1, 'clave202');

INSERT INTO CLIENTE (dni, nombre, telefono, sexo, fecha_naci, direccion) VALUES
('54321678', 'Pedro Castillo', '987654326', 'M', '1985-06-15', 'Calle Tornillos 203'),
('65432178', 'Lucia Fernandez', '987654327', 'F', '1990-07-20', 'Av. Herramientas 456'),
('76543217', 'Andres Gomez', '987654328', 'M', '1988-08-25', 'Jr. Clavos 789'),
('87654329', 'Rosa Herrera', '987654329', 'F', '1975-09-30', 'Psj. Pinturas 123'),
('98765430', 'Roberto Morales', '987654330', 'M', '1982-10-05', 'Av. Maderas 456'),
('11221133', 'Carla Rojas', '987654331', 'F', '1992-11-10', 'Calle Fierros 789'),
('22113344', 'Miguel Diaz', '987654332', 'M', '1986-12-15', 'Jr. Cementos 101'),
('33224455', 'Sofia Torres', '987654333', 'F', '1995-01-20', 'Psj. Metales 202'),
('44335566', 'Ricardo Reyes', '987654334', 'M', '1978-02-25', 'Av. Soldaduras 303'),
('55446677', 'Gabriela Vega', '987654335', 'F', '1989-03-30', 'Calle Electricidad 404'),
('66557788', 'Raul Salinas', '987654336', 'M', '1984-04-05', 'Jr. Herramientas 505'),
('77668899', 'Laura Calderon', '987654337', 'F', '1991-05-10', 'Psj. Tubos 606'),
('88779900', 'Oscar Chavez', '987654338', 'M', '1987-06-15', 'Av. Ladrillos 707'),
('99880011', 'Patricia Ramirez', '987654339', 'F', '1983-07-20', 'Calle Aceros 808'),
('10991022', 'Alberto Fuentes', '987654340', 'M', '1976-08-25', 'Jr. Maderas 909');

INSERT INTO VENTA (numventa, fecha, idempleado, idcliente) VALUES
('0001', '2024-08-01', 1, 1),('0002', '2024-08-02', 2, 2),('0003', '2024-08-03', 3, 3),
('0004', '2024-08-04', 4, 4),('0005', '2024-08-05', 5, 5),('0006', '2024-08-06', 1, 6),
('0007', '2024-08-07', 2, 7),('0008', '2024-08-08', 3, 8),('0009', '2024-08-09', 4, 9),
('0010', '2024-08-10', 5, 10),('0011', '2024-08-11', 1, 11),('0012', '2024-08-12', 2, 12),
('0013', '2024-08-13', 3, 13),('0014', '2024-08-14', 4, 14),('0015', '2024-08-15', 5, 15);

INSERT INTO CATEGORIA (nombre, descripcion) VALUES
('Adhesivos', 'Pegamentos y productos adhesivos.'),
('Quimicos', 'Productos quimicos para diferentes usos.'),
('Seguridad Personal', 'Equipos de proteccion personal.'),
('Baterias', 'Baterias y fuentes de energia.'),
('Pinturas', 'Pinturas y productos relacionados.'),
('Limpieza', 'Productos de limpieza y mantenimiento.'),
('Iluminacion', 'Productos y equipos de iluminacion.'),
('Fontaneria', 'Productos para instalaciones de agua y fontaneria.'),
('Jardineria', 'Herramientas y productos para jardineria.'),
('Ferreteria Menor', 'Articulos de ferreteria de pequeno tamano.'),
('Electricidad', 'Productos y materiales electricos.'),
('Cerrajeria', 'Productos para la instalacion y mantenimiento de cerraduras.'),
('Seguridad Industrial', 'Equipos y productos para la seguridad en el trabajo.'),
('Materiales de Construccion', 'Materiales utilizados en la construccion de edificios.'),
('Productos Automotrices', 'Productos y herramientas para el mantenimiento de vehiculos.');

INSERT INTO MARCA (nombre) VALUES
('Loctite'),('Tesa'),('Duracell'),('Energizer'),('Crown'),('Rust-Oleum'),('Fischer'),
('Stanley'),('Bosch'),('Makita'),('DeWalt'),('Truper'),('3M'),('Philips'),('Black & Decker');

INSERT INTO PRODUCTO (nombre, costo, preciounit, stock, fecha_venci, idmarca, idcategoria) VALUES
('Adhesivo Epoxico', 5.00, 8.00, 100, '2025-06-30', 1, 1), 
('Pintura Acrilica', 15.00, 25.00, 80, '2024-12-31', 6, 5), 
('Baterias Alcalinas', 2.00, 5.00, 200, '2026-01-15', 3, 4), 
('Guantes de Nitrilo', 1.50, 3.00, 500, '2025-11-30', 13, 3), 
('Filtro de Agua', 10.00, 18.00, 70, '2024-09-30', 7, 8),
('Limpiador Multiuso', 3.50, 6.00, 150, '2024-11-15', 11, 6),
('Extintor de Incendios', 50.00, 75.00, 30, '2027-10-10', 9, 13), 
('Cinta Aislante', 0.50, 1.00, 300, '2026-05-01', 2, 10),
('Aceite para Motosierra', 8.00, 12.00, 60, '2025-07-01', 5, 15),
('Mascarillas Desechables', 0.20, 0.50, 1000, '2024-10-01', 14, 3),
('Spray Anti-Corrosion', 12.00, 18.00, 40, '2026-02-15', 8, 2),
('Desinfectante de Manos', 1.00, 3.00, 500, '2024-09-01', 10, 6), 
('Bateria de Litio CR2032', 0.80, 1.50, 800, '2027-04-01', 4, 4), 
('Sellador de Silicona', 6.00, 10.00, 90, '2025-08-15', 12, 1), 
('Insecticida en Aerosol', 3.00, 5.00, 200, '2025-09-01', 15, 9); 

INSERT INTO DETALLE_VENTA (idventa, idproducto, cantidad, precio) VALUES
('0001', 1, 2, 400.00),('0002', 3, 1, 25.00),('0003', 4, 3, 45.00),
('0004', 5, 4, 20.00),('0005', 2, 1, 400.00),('0006', 6, 2, 240.00),
('0007', 7, 1, 180.00),('0008', 8, 1, 270.00),('0009', 9, 1, 500.00),
('0010', 10, 3, 45.00),('0011', 11, 4, 16.00),('0012', 12, 1, 35.00),
('0013', 13, 2, 300.00),('0014', 14, 1, 700.00),('0015', 15, 1, 700.00);

-- ===================== CONSULTAS =====================

-- 1. Empleados que ingresaron en el último año y ganan más de 1700
SELECT nombre, telefono, fecha_ingreso, salario
FROM empleado
WHERE fecha_ingreso >= CURRENT_DATE - INTERVAL '1 year'
AND salario > 1700;

-- 2. Productos con stock menor a 50 y precio unitario mayor a 150
SELECT nombre, stock, preciounit
FROM producto
WHERE stock < 50
AND preciounit > 150;

-- 3. Empleados que realizaron ventas en la última semana
SELECT e.nombre AS empleado, v.fecha AS fechaventa
FROM empleado e
INNER JOIN venta v ON e.idempleado = v.idempleado
WHERE v.fecha >= CURRENT_DATE - INTERVAL '7 days';

-- 4. Productos y marcas con stock menor a 100
SELECT p.nombre AS producto, m.nombre AS marca, p.stock
FROM producto p
INNER JOIN marca m ON p.idmarca = m.idmarca
WHERE p.stock < 100;

-- 5. Ventas del último mes
SELECT c.nombre AS cliente, e.nombre AS empleado, v.numventa
FROM venta v
INNER JOIN cliente c ON v.idcliente = c.idcliente
INNER JOIN empleado e ON v.idempleado = e.idempleado
WHERE v.fecha >= CURRENT_DATE - INTERVAL '1 month';

-- 6. Detalle de ventas de un cliente específico
SELECT c.nombre AS cliente, p.nombre AS producto, dv.cantidad, dv.precio
FROM detalle_venta dv
INNER JOIN venta v ON dv.idventa = v.numventa
INNER JOIN producto p ON dv.idproducto = p.idproducto
INNER JOIN cliente c ON v.idcliente = c.idcliente
WHERE c.nombre = 'Pedro Castillo';

-- ===================== VIEWS =====================

CREATE VIEW V_CONSULTA_DETALLE AS
SELECT dv.idventa, dv.cantidad, p.nombre, dv.precio,
       c.nombre AS cliente, v.fecha, dv.precio * dv.cantidad AS total,
       e.nombre AS nombreempleado, p.costo
FROM detalle_venta dv
INNER JOIN producto p ON dv.idproducto = p.idproducto
INNER JOIN venta v ON dv.idventa = v.numventa
INNER JOIN cliente c ON v.idcliente = c.idcliente
INNER JOIN empleado e ON v.idempleado = e.idempleado;

CREATE VIEW V_CONSULTA_DETALLEVENTA AS
SELECT v.numventa, dv.cantidad, p.nombre, dv.precio,
       c.nombre AS cliente, v.fecha, dv.precio * dv.cantidad AS total,
       e.nombre AS nombreempleado, p.costo
FROM detalle_venta dv
INNER JOIN venta v ON dv.idventa = v.numventa
INNER JOIN cliente c ON v.idcliente = c.idcliente
INNER JOIN producto p ON dv.idproducto = p.idproducto
INNER JOIN empleado e ON v.idempleado = e.idempleado;

SELECT * FROM V_CONSULTA_DETALLE LIMIT 5;
SELECT * FROM V_CONSULTA_DETALLEVENTA LIMIT 5;

SELECT * FROM EMPLEADO LIMIT 5;
SELECT * FROM CLIENTE LIMIT 5;
