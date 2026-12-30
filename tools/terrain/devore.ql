[out:json][timeout:35][date:"2026-12-29T09:35:05Z"];
way["highway"~"^(motorway|motorway_link|trunk|trunk_link|primary)$"](34.201,-117.456,34.254,-117.398)->.roads;
(.roads; way["highway"]["bridge"](34.201,-117.456,34.254,-117.398);way["railway"]["bridge"](34.201,-117.456,34.254,-117.398););
out geom;
relation(bw.roads)["type"="restriction"];out body;
