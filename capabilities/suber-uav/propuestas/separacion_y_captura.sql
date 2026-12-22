-- PROPUESTA SIN NÚMERO. No está en migrations/ y no se aplica sola.
--
-- El repositorio local declara 21 migraciones y este tiene 9. Numerarla aquí como 0010
-- chocaría con la que ya existe allí. Se numera después de comparar los dos (M0).
-- tests/integration/test_int_uav_07_08_09.py la aplica sobre el esquema vigente.
--
-- Qué añade, y por qué en el motor: hoy la autoaprobación la rechaza el código, y un INSERT
-- directo se la salta.

-- Autor de la propuesta. Nulo en las filas anteriores: no se inventa quién fue.
ALTER TABLE asset_proposal ADD COLUMN proposed_by uuid;

CREATE OR REPLACE FUNCTION review_maker_checker() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.verdict <> 'accepted_by_expert' THEN
        RETURN NEW;
    END IF;
    IF EXISTS (SELECT 1 FROM asset_proposal
                WHERE detection_id = NEW.detection_id AND proposed_by = NEW.actor) THEN
        RAISE EXCEPTION 'CASTUO_MAKER_CHECKER: quien propone no puede aceptar'
            USING ERRCODE = 'restrict_violation';
    END IF;
    IF EXISTS (SELECT 1 FROM asset_proposal
                WHERE detection_id = NEW.detection_id AND proposed_by IS NULL) THEN
        RAISE EXCEPTION 'CASTUO_MAKER_CHECKER: hay una propuesta sin autor conocido'
            USING ERRCODE = 'restrict_violation';
    END IF;
    RETURN NEW;
END;
$$;

CREATE TRIGGER review_maker_checker_guard BEFORE INSERT ON review
    FOR EACH ROW EXECUTE FUNCTION review_maker_checker();

-- `occurred_at` es la hora de captura. La de recepción va aparte y fuera del hash: es de
-- quien recibe, no del hecho. Primero la columna y después el valor por defecto, para que
-- las filas anteriores queden en nulo y no con la hora de esta migración.
ALTER TABLE trace_event ADD COLUMN received_at timestamptz;
ALTER TABLE trace_event ALTER COLUMN received_at SET DEFAULT now();
