city_graph = {

    "Main Warehouse": {
        "City Hospital": 4,
        "Central School": 6
    },

    "City Hospital": {
        "Main Warehouse": 4,
        "Green Park": 5,
        "Charging Hub Alpha": 3
    },

    "Central School": {
        "Main Warehouse": 6,
        "Tech Mall": 7
    },

    "Green Park": {
        "City Hospital": 5,
        "Emergency Hub": 4,
        "Residential Area": 6
    },

    "Tech Mall": {
        "Central School": 7,
        "Charging Hub Beta": 5
    },

    "Charging Hub Alpha": {
        "City Hospital": 3,
        "Emergency Hub": 2
    },

    "Charging Hub Beta": {
        "Tech Mall": 5,
        "Residential Area": 4
    },

    "Emergency Hub": {
        "Green Park": 4,
        "Charging Hub Alpha": 2,
        "Residential Area": 3
    },

    "Residential Area": {
        "Green Park": 6,
        "Charging Hub Beta": 4,
        "Emergency Hub": 3
    }
}