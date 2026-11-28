-- Mejoras de salón: indicaciones por plato, platos agotados y forma de pago.
alter table detalles_pedido add column nota varchar(120);

alter table productos add column agotado boolean default false not null;

alter table pagos add column forma_pago varchar(10) default 'EFECTIVO' not null;
alter table pagos add constraint chk_pagos_forma check (forma_pago in ('EFECTIVO', 'YAPE'));
alter table pagos add column referencia varchar(20);
create index idx_pagos_referencia on pagos (referencia);
