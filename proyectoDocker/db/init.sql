-- db/init.sql
-- Este script se ejecuta automáticamente la primera vez que se inicia la DB

-- Crear usuario para la aplicación (si no existe)
DO
$do$
BEGIN
   IF NOT EXISTS (
      SELECT FROM pg_catalog.pg_roles WHERE rolname = 'ppt_user'
   ) THEN
      CREATE USER ppt_user WITH PASSWORD 'changeme' LOGIN;
      RAISE NOTICE '✅ Usuario ppt_user creado';
   ELSE
      RAISE NOTICE 'ℹ️ Usuario ppt_user ya existe';
   END IF;
END
$do$;

-- Crear base de datos (si no existe) con el propietario correcto
SELECT 'CREATE DATABASE ppt_history OWNER ppt_user'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'ppt_history')\gexec

-- Conectar a la base de datos
\c ppt_history

-- Crear tabla historial (si no existe)
CREATE TABLE IF NOT EXISTS historial (
    id SERIAL PRIMARY KEY,
    jugada_usuario VARCHAR(10) NOT NULL,
    jugada_computadora VARCHAR(10) NOT NULL,
    resultado VARCHAR(10) NOT NULL,
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Dar permisos completos
GRANT ALL PRIVILEGES ON DATABASE ppt_history TO ppt_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO ppt_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO ppt_user;

-- Asegurar que ppt_user es el propietario de la tabla
ALTER TABLE historial OWNER TO ppt_user;

-- Mensaje de confirmación
DO $$ 
BEGIN 
    RAISE NOTICE '✅ Base de datos inicializada correctamente';
    RAISE NOTICE '✅ Tabla historial lista con propietario ppt_user';
END $$;

-- Insertar datos de ejemplo (opcional - comenta si no los quieres)
INSERT INTO historial (jugada_usuario, jugada_computadora, resultado) 
SELECT 'piedra', 'tijera', 'Ganaste'
WHERE NOT EXISTS (SELECT 1 FROM historial LIMIT 1);

INSERT INTO historial (jugada_usuario, jugada_computadora, resultado) 
SELECT 'papel', 'piedra', 'Ganaste'
WHERE NOT EXISTS (SELECT 2 FROM historial WHERE id = 2);

INSERT INTO historial (jugada_usuario, jugada_computadora, resultado) 
SELECT 'tijera', 'papel', 'Ganaste'
WHERE NOT EXISTS (SELECT 3 FROM historial WHERE id = 3);
