CREATE TABLE printers (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE
);
CREATE TABLE materials (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
CREATE TABLE requests (
    id INTEGER PRIMARY KEY,
    part_name TEXT NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    material_id INTEGER NOT NULL REFERENCES materials(id),
    status TEXT NOT NULL CHECK (status IN ('queued','printing','completed','cancelled','review'))
);
CREATE TABLE print_attempts (
    id INTEGER PRIMARY KEY,
    request_id INTEGER NOT NULL REFERENCES requests(id),
    printer_id INTEGER NOT NULL REFERENCES printers(id),
    job_id TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('printing','completed','cancelled')),
    UNIQUE (printer_id, job_id)
);
INSERT INTO printers VALUES (1,'FullHeat'), (2,'FullHeat2'), (3,'Учебный 3');
INSERT INTO materials VALUES (1,'PLA'), (2,'PETG'), (3,'ABS'), (4,'TPU'), (5,'PLA Silk');
-- Строки requests передаёт тренажёр.
INSERT INTO print_attempts VALUES
    (1,27,2,'T001','completed'), (2,27,2,'T002','cancelled'),
    (3,28,1,'T003','cancelled'), (4,28,1,'T004','cancelled'), (5,28,1,'T005','completed'),
    (6,30,1,'T006','printing'), (7,32,3,'T007','cancelled'),
    (8,34,2,'T008','completed'), (9,34,2,'T009','completed'),
    (10,34,2,'T010','completed'), (11,34,2,'T011','completed'),
    (12,35,3,'T012','printing'),
    (13,37,2,'T013','cancelled'), (14,37,2,'T014','completed'),
    (15,38,1,'T015','cancelled'), (16,38,1,'T016','cancelled'),
    (17,40,1,'T017','completed'),
    (18,41,3,'T018','completed'), (19,41,3,'T019','cancelled'), (20,41,3,'T020','completed');
