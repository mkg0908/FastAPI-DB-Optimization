
CREATE TABLE IF NOT EXISTS items (
  id SERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  price_cents INT NOT NULL DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_items_name ON items (name);

INSERT INTO items (name, price_cents) VALUES
('widget alpha', 1299),
('widget beta', 1499),
('widget gamma', 1799),
('gadget pro', 2599),
('gizmo lite',  899);
