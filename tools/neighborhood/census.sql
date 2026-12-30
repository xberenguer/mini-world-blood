-- VR census v1. IDs are positive OSM source IDs in their own namespaces.
PRAGMA user_version=1;
CREATE TABLE meta(key TEXT PRIMARY KEY, value TEXT NOT NULL) WITHOUT ROWID;
CREATE TABLE ways(
 id INTEGER PRIMARY KEY, highway TEXT NOT NULL, tags TEXT NOT NULL,
 mask INTEGER NOT NULL, rank INTEGER NOT NULL, access TEXT NOT NULL,
 dirs INTEGER NOT NULL, reason TEXT NOT NULL, node_count INTEGER NOT NULL,
 length_m REAL NOT NULL, valley_m REAL NOT NULL, city_m REAL NOT NULL
);
CREATE TABLE nodes(
 id INTEGER PRIMARY KEY, x64 INTEGER NOT NULL, y64 INTEGER NOT NULL,
 tags TEXT NOT NULL DEFAULT '{}'
);
CREATE TABLE way_nodes(
 way_id INTEGER NOT NULL REFERENCES ways(id), seq INTEGER NOT NULL,
 node_id INTEGER NOT NULL REFERENCES nodes(id), PRIMARY KEY(way_id,seq)
) WITHOUT ROWID;
CREATE TABLE turns(id INTEGER PRIMARY KEY, tags TEXT NOT NULL, members TEXT NOT NULL);
CREATE TABLE passage(node_id INTEGER PRIMARY KEY REFERENCES nodes(id), kind TEXT NOT NULL);
-- Build after ingest
CREATE INDEX by_node ON way_nodes(node_id);
CREATE INDEX by_highway ON ways(highway);
CREATE VIEW tagged_nodes AS SELECT id,x64,y64,tags FROM nodes WHERE tags <> '{}';
CREATE VIEW vertices AS SELECT w.way_id,w.seq,n.id AS node_id,n.x64,n.y64
 FROM way_nodes AS w JOIN nodes AS n ON n.id=w.node_id;
