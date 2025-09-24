CREATE TABLE visaciones_precargada (
    id SERIAL PRIMARY KEY,
    titulo VARCHAR(200) NOT NULL,
    nombreOrganismo VARCHAR(200),
    correoOrganismo1 VARCHAR(100),
    correoOrganismo2 VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TYPE estado_visacion AS ENUM ('Previa', 'Observada', 'Definitiva');

//  -----  IN USED

ALTER TABLE tabla_origen
ADD COLUMN nueva_columna_id INTEGER,
ADD CONSTRAINT fk_nueva_columna
FOREIGN KEY (nueva_columna_id) 
REFERENCES tabla_destino(id_columna_destino)
ON DELETE CASCADE  -- o SET NULL, SET DEFAULT, RESTRICT, NO ACTION
ON UPDATE CASCADE;

CREATE TABLE visaciones_estadosplantillas (
    id SERIAL PRIMARY KEY,
    numero INT NOT NULL,
    nombre VARCHAR(200) NOT NULL,
    background VARCHAR(6) NOT NULL,
    texto VARCHAR(6) NOT NULL,
    archivoObligatorio BOOLEAN DEFAULT FALSE,
    labelArchivo VARCHAR(50) NOT NULL,
    tituloModal VARCHAR(200) NOT NULL,
    avanzaCliente BOOLEAN DEFAULT FALSE, 
    activeMail BOOLEAN DEFAULT FALSE,
    plantilla_id INT,
    comitentesentidades_id INT NULL,
    diasEstimados INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_plantilla
        FOREIGN KEY (plantilla_id) 
        REFERENCES public."Mails_plantillas"(id),
     CONSTRAINT fk_entidades
        FOREIGN KEY (comitentesentidades_id) 
        REFERENCES public."Comitentes_entidades"(id) 
);

CREATE TABLE visaciones_encomiendas (
    id SERIAL PRIMARY KEY,
    estadosplantillas_id INt,
    encomiendaprofesional_id INT,
    fechacaducidad DATE NOT NULL,
    fechaestimacion DATE NOT NULL,
    estado estado_visacion DEFAULT 'Previa',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_estadosplantillas
        FOREIGN KEY (estadosplantillas_id) 
        REFERENCES public."visaciones_estadosplantillas"(id),
        CONSTRAINT fk_encomiendaprofesional
        FOREIGN KEY (encomiendaprofesional_id)
        REFERENCES public."Expedientes_encomiendaprofesional"(id),
);

CREATE TABLE visaciones_observaciones (
    id SERIAL PRIMARY KEY,
    visacionesencomiendas_id INt,
    fecharegistrada DATE NOT NULL,
    observaciones VARCHAR(255) DEFAULT NULL,
    archivo TEXT DEFAULT NULL,
    estado estado_visacion DEFAULT 'Previa',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_visacionesencomiendas
        FOREIGN KEY (visacionesencomiendas_id) 
        REFERENCES public."visaciones_encomiendas"(id)
);

-- NEW CAMPOS
ALTER TABLE visaciones_encomiendas ADD COLUMN lista_correlativos INTEGER[] DEFAULT NULL;

-- AGRUPACION DE VISACIONES --- NEW


CREATE TABLE agrupacion_visaciones (
    id SERIAL PRIMARY KEY,
    nombre_grupo VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
);

CREATE TABLE agrupacion_visaciones_visaciones_encomiendas(
    id SERIAL PRIMARY KEY,
    agrupacion_visaciones_id INT,
    visaciones_encomiendas_id INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_agrupacionesvisaciones
        FOREIGN KEY (agrupacion_visaciones_id) 
        REFERENCES public."agrupacion_visaciones"(id),
     CONSTRAINT estados_plantillas_fkey
        FOREIGN KEY (visaciones_encomiendas_id) 
        REFERENCES public."visaciones_estadosplantillas"(id),
);

ALTER TABLE agrupacion_visaciones_visaciones_encomiendas
ADD CONSTRAINT estados_plantillas_fkey
FOREIGN KEY (visaciones_encomiendas_id)
REFERENCES visaciones_estadosplantillas (id)
ON DELETE CASCADE
ON UPDATE CASCADE;


--- ESSTADOS DE ENCOMIENDA- -- NEW
CREATE TABLE controlestados (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    numero INTEGER NOT NULL,
    es_ultimo BOOLEAN DEFAULT FALSE,
    color_texto VARCHAR(20),
    color_fondo VARCHAR(20),
    CONSTRAINT chk_numero_positivo CHECK (numero >= 0),
    CONSTRAINT uq_numero UNIQUE (numero),
    CONSTRAINT uq_nombre UNIQUE (nombre)
);
ALTER TABLE visaciones_encomiendas DROP COLUMN estado;

ALTER TABLE visaciones_observaciones DROP COLUMN estado;
ALTER TABLE visaciones_observaciones ADD COLUMN estado VARCHAR(100)
ALTER TABLE visaciones_encomiendas 
ADD COLUMN estado_id INTEGER REFERENCES controlestados(id);
ALTER TABLE visaciones_estadosplantillas 
ADD COLUMN listaestadosid INTEGER[];