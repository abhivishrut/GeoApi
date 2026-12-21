# API

GET / returns the manifest. GET /locations returns a paginated list with total, limit, offset and results. GET /locations/{id} returns a record. GET /locations/random returns one record. GET /categories and /statistics return catalog metadata.

Filters on /locations include q, category, country, state, city, discovery_type, mystery_status, verification_status and has_photos. Use lat, lon and radius_km for nearby results ordered by distance_km. Limit defaults to 50, maximum 200. Offset defaults to zero.

Example /locations?discovery_type=Satellite&limit=10

Discovery types describe the documented source view. A Street View link opens a viewpoint request and does not guarantee a particular historical panorama.
