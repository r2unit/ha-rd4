DOMAIN = "rd4"

API_BASE_URL = "https://data.rd4.nl/api/v1"

CONF_POSTAL_CODE = "postal_code"
CONF_HOUSE_NUMBER = "house_number"
CONF_HOUSE_NUMBER_EXTENSION = "house_number_extension"

WASTE_TYPE_GFT = "gft"
WASTE_TYPE_PMD = "pmd"
WASTE_TYPE_PAPER = "paper"
WASTE_TYPE_RESIDUAL = "residual_waste"
WASTE_TYPE_BEST_BAG = "best_bag"
WASTE_TYPE_CHRISTMAS_TREES = "christmas_trees"
WASTE_TYPE_PRUNING = "pruning_waste"
WASTE_TYPE_TEXTILE = "textile"

WASTE_TYPES = {
    WASTE_TYPE_GFT: "GFT",
    WASTE_TYPE_PMD: "PMD",
    WASTE_TYPE_PAPER: "Papier",
    WASTE_TYPE_RESIDUAL: "Restafval",
    WASTE_TYPE_BEST_BAG: "BEST-tas",
    WASTE_TYPE_CHRISTMAS_TREES: "Kerstbomen",
    WASTE_TYPE_PRUNING: "Snoeiafval",
    WASTE_TYPE_TEXTILE: "Textiel",
}

WASTE_TYPE_ICONS = {
    WASTE_TYPE_GFT: "mdi:leaf",
    WASTE_TYPE_PMD: "mdi:recycle",
    WASTE_TYPE_PAPER: "mdi:newspaper",
    WASTE_TYPE_RESIDUAL: "mdi:trash-can",
    WASTE_TYPE_BEST_BAG: "mdi:tshirt-crew",
    WASTE_TYPE_CHRISTMAS_TREES: "mdi:pine-tree",
    WASTE_TYPE_PRUNING: "mdi:tree",
    WASTE_TYPE_TEXTILE: "mdi:hanger",
}

UPDATE_INTERVAL_HOURS = 6
