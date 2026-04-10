-- =============================================================
-- Palo Blanco - Buscador de Propiedades
-- schema.sql: Creación de la tabla principal de propiedades
-- =============================================================

SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

CREATE DATABASE IF NOT EXISTS propiedades_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE propiedades_db;

-- Tabla principal de propiedades inmobiliarias
CREATE TABLE IF NOT EXISTS propiedades (
  id                INT            NOT NULL AUTO_INCREMENT,
  titulo            VARCHAR(200)   NOT NULL COMMENT 'Título descriptivo de la propiedad',
  descripcion       TEXT                    COMMENT 'Descripción detallada de la propiedad',
  tipo              VARCHAR(50)    NOT NULL COMMENT 'Tipo: casa, departamento, terreno, oficina',
  precio            DECIMAL(12,2)  NOT NULL COMMENT 'Precio en Quetzales (GTQ)',
  habitaciones      INT                     COMMENT 'Número de habitaciones',
  banos             INT                     COMMENT 'Número de baños',
  area_m2           DECIMAL(8,2)            COMMENT 'Área en metros cuadrados',
  ubicacion         VARCHAR(100)            COMMENT 'Zona o sector en Ciudad de Guatemala',
  fecha_publicacion DATE                    COMMENT 'Fecha en que se publicó la propiedad',
  imagen            VARCHAR(256)            COMMENT 'Ruta de la imagen, e.g. /images/1.jpg',
  PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
