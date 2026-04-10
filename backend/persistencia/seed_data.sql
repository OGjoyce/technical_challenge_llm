-- =============================================================
-- Palo Blanco - Buscador de Propiedades
-- seed_data.sql: 15 propiedades de ejemplo en Ciudad de Guatemala
-- =============================================================

SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

USE propiedades_db;

INSERT INTO propiedades
  (titulo, descripcion, tipo, precio, habitaciones, banos, area_m2, ubicacion, fecha_publicacion, imagen)
VALUES

-- 1. Casa Zona 10
(
  'Casa moderna en Zona 10',
  'Amplia casa de dos niveles ubicada en el corazón de la Zona Viva. Acabados de lujo, cocina integral, jardín privado y garaje para 3 vehículos. Cerca de centros comerciales, restaurantes y colegios internacionales.',
  'casa', 3500000.00, 4, 3, 280.00, 'Zona 10, Ciudad de Guatemala',
  '2024-09-15', '/images/1.jpg'
),

-- 2. Departamento Zona 4
(
  'Departamento ejecutivo en Zona 4',
  'Moderno departamento en edificio corporativo con vista panorámica a la ciudad. Incluye área de gimnasio, piscina y salón de eventos. Ideal para ejecutivos y profesionales.',
  'departamento', 1200000.00, 2, 2, 95.00, 'Zona 4, Ciudad de Guatemala',
  '2024-10-01', '/images/2.jpg'
),

-- 3. Casa Zona 15
(
  'Casa familiar en Vista Hermosa, Zona 15',
  'Hermosa residencia en condominio privado con seguridad 24/7. Amplio jardín, cuarto de servicio, bodega y cochera techada. Colegio bilingüe a 5 minutos.',
  'casa', 2800000.00, 3, 3, 220.00, 'Zona 15, Vista Hermosa, Ciudad de Guatemala',
  '2024-08-20', '/images/3.jpg'
),

-- 4. Terreno Zona 16
(
  'Terreno en condominio Zona 16',
  'Terreno plano dentro de condominio cerrado con todos los servicios. Excelente ubicación para construir casa a medida. Cuentas con planos de construcción incluidos.',
  'terreno', 950000.00, NULL, NULL, 300.00, 'Zona 16, Ciudad de Guatemala',
  '2024-11-05', '/images/4.jpg'
),

-- 5. Oficina Zona 9
(
  'Oficina prime en Torre Empresarial Zona 9',
  'Piso completo en edificio clase A. Incluye recepción, sala de reuniones, 10 estaciones de trabajo y 2 baños privados. Parqueo incluido en edificio con seguridad.',
  'oficina', 2100000.00, NULL, 2, 180.00, 'Zona 9, Ciudad de Guatemala',
  '2024-07-30', '/images/5.jpg'
),

-- 6. Casa Zona 10 (segunda)
(
  'Residencia de lujo en Oaklands, Zona 10',
  'Exclusiva residencia dentro de condominio de alta plusvalía. Diseño arquitectónico contemporáneo, domótica integrada, piscina privada, terraza y cuarto de servicio independiente.',
  'casa', 6500000.00, 5, 4, 480.00, 'Zona 10, Ciudad de Guatemala',
  '2024-06-12', '/images/6.jpg'
),

-- 7. Departamento Zona 13
(
  'Apartamento cerca del Aeropuerto, Zona 13',
  'Práctico apartamento a 10 minutos del Aeropuerto Internacional La Aurora. Ideal para viajeros frecuentes. Edificio con seguridad permanente y estacionamiento propio.',
  'departamento', 850000.00, 2, 1, 80.00, 'Zona 13, Ciudad de Guatemala',
  '2024-12-01', '/images/7.jpg'
),

-- 8. Casa Cayalá
(
  'Casa en Ciudad Cayalá',
  'Preciosa casa en la ciudad más innovadora de Guatemala. Diseño neo-clásico, acabados importados, balcón con vista a la plaza. A pasos de restaurantes, tiendas y parques.',
  'casa', 4200000.00, 3, 3, 260.00, 'Cayalá, Ciudad de Guatemala',
  '2024-09-28', '/images/8.jpg'
),

-- 9. Terreno Carretera a El Salvador
(
  'Terreno comercial Carretera a El Salvador',
  'Terreno en esquina sobre Carretera a El Salvador km 14.5. Alta visibilidad y flujo vehicular. Ideal para local comercial, restaurante o bodega. Servicios completos en el lugar.',
  'terreno', 1800000.00, NULL, NULL, 600.00, 'Carretera a El Salvador, Ciudad de Guatemala',
  '2024-10-15', '/images/9.jpg'
),

-- 10. Departamento Zona 14
(
  'Penthouse en Zona 14',
  'Espectacular penthouse con terraza privada de 80 m² y vistas de 360° a la ciudad. Acabados europeos, cocina abierta tipo isla, cuarto de juegos y bodega privada.',
  'departamento', 3800000.00, 3, 3, 320.00, 'Zona 14, Ciudad de Guatemala',
  '2024-05-20', '/images/10.jpg'
),

-- 11. Casa Zona 15 (segunda)
(
  'Casa con jardín amplio en Zona 15',
  'Espaciosa casa de un nivel con jardín de 400 m². Perfecta para familias con niños. Cuarto de servicio, lavandería independiente, cochera para 2 autos y bodega.',
  'casa', 1950000.00, 3, 2, 190.00, 'Zona 15, Ciudad de Guatemala',
  '2024-11-18', '/images/11.jpg'
),

-- 12. Oficina Zona 10
(
  'Oficina boutique en Zona 10',
  'Elegante oficina en edificio boutique con lobby de diseño. Ideal para despacho jurídico, consultora o agencia creativa. Incluye sala de reuniones compartida y recepcionista de edificio.',
  'oficina', 1350000.00, NULL, 1, 120.00, 'Zona 10, Ciudad de Guatemala',
  '2024-08-05', '/images/12.jpg'
),

-- 13. Casa Muxbal
(
  'Casa en condominio Muxbal',
  'Moderna casa en exclusivo condominio con club de playa privado, campo de golf y canchas de tenis. Vista al lago, amplia sala-comedor, cocina equipada y área de BBQ.',
  'casa', 5200000.00, 4, 4, 380.00, 'Muxbal, Ciudad de Guatemala',
  '2024-07-10', '/images/13.jpg'
),

-- 14. Terreno Zona 10
(
  'Terreno residencial en Zona 10',
  'Terreno plano en calle privada de Zona 10. Todos los servicios disponibles. Excelente oportunidad de inversión en una de las zonas de mayor plusvalía de la ciudad.',
  'terreno', 2400000.00, NULL, NULL, 400.00, 'Zona 10, Ciudad de Guatemala',
  '2024-12-10', '/images/14.jpg'
),

-- 15. Departamento Zona 1
(
  'Loft histórico en Centro Histórico, Zona 1',
  'Único loft en edificio restaurado del Centro Histórico de Guatemala. Techos altos, ventanales amplios y detalles arquitectónicos originales. Ideal para artistas, nómadas digitales o inversión en Airbnb.',
  'departamento', 680000.00, 1, 1, 75.00, 'Zona 1, Centro Histórico, Ciudad de Guatemala',
  '2024-10-25', '/images/15.jpg'
);
