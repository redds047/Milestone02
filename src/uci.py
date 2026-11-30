"""Load the UCI Flags table (Forsyth, 1990) with readable column names."""
import pandas as pd

COLUMNS = [
    "name", "landmass", "zone", "area", "population", "language", "religion",
    "bars", "stripes", "colours", "red", "green", "blue", "gold", "white",
    "black", "orange", "mainhue", "circles", "crosses", "saltires", "quarters",
    "sunstars", "crescent", "triangle", "icon", "animate", "text",
    "topleft", "botright",
]

LANDMASS = {1: "N. America", 2: "S. America", 3: "Europe", 4: "Africa",
            5: "Asia", 6: "Oceania"}
ZONE = {1: "NE", 2: "SE", 3: "SW", 4: "NW"}
LANGUAGE = {1: "English", 2: "Spanish", 3: "French", 4: "German", 5: "Slavic",
            6: "Other Indo-European", 7: "Chinese", 8: "Arabic",
            9: "Japanese/Turkish/Finnish/Magyar", 10: "Other"}
RELIGION = {0: "Catholic", 1: "Other Christian", 2: "Muslim", 3: "Buddhist",
            4: "Hindu", 5: "Ethnic", 6: "Marxist", 7: "Other"}

COLOR_FLAGS = ["red", "green", "blue", "gold", "white", "black", "orange"]
COUNT_COLS = ["bars", "stripes", "colours", "circles", "crosses", "saltires",
              "quarters", "sunstars"]
BINARY_SHAPES = ["crescent", "triangle", "icon", "animate", "text"]
CATEGORICAL = ["landmass", "zone", "language", "religion",
               "mainhue", "topleft", "botright"]

# UCI name -> ISO code of the flag image. None = the state no longer exists
# and today's flags don't match its 1986 flag.
NAME_TO_ISO = {
    "Antigua-Barbuda": "AG", "Argentine": "AR", "Bolivia": "BO",
    "British-Virgin-Isles": "VG", "Brunei": "BN", "Burkina": "BF",
    "Burma": "MM", "Cape-Verde-Islands": "CV", "China": "CN",
    "Comorro-Islands": "KM", "Congo": "CG", "Czechoslovakia": "CZ",
    "Faeroes": "FO", "Falklands-Malvinas": "FK", "Germany-DDR": None,
    "Germany-FRG": "DE", "Guinea-Bissau": "GW", "Iran": "IR",
    "Ivory-Coast": "CI", "Kampuchea": "KH", "Laos": "LA", "Malagasy": "MG",
    "Maldive-Islands": "MV", "Marianas": "MP", "Micronesia": "FM",
    "Netherlands-Antilles": None, "North-Korea": "KP", "North-Yemen": None,
    "Parguay": "PY", "Sao-Tome": "ST", "Soloman-Islands": "SB",
    "South-Korea": "KR", "South-Yemen": None, "St-Helena": "SH",
    "St-Kitts-Nevis": "KN", "St-Lucia": "LC", "St-Vincent": "VC",
    "Surinam": "SR", "Swaziland": "SZ", "Syria": "SY", "Taiwan": "TW",
    "Tanzania": "TZ", "Trinidad-Tobago": "TT", "Turkey": "TR",
    "Turks-Cocos-Islands": "TC", "UAE": "AE", "UK": "GB",
    "US-Virgin-Isles": "VI", "USA": "US", "USSR": None, "Vatican-City": "VA",
    "Venezuela": "VE", "Western-Samoa": "WS", "Yugoslavia": None,
    "Zaire": None,
}


def load(path):
    return pd.read_csv(path, header=None, names=COLUMNS)


def decode(df):
    """Replace the integer codes with readable labels."""
    out = df.copy()
    out["landmass"] = out["landmass"].map(LANDMASS)
    out["zone"] = out["zone"].map(ZONE)
    out["language"] = out["language"].map(LANGUAGE)
    out["religion"] = out["religion"].map(RELIGION)
    return out


def iso_code(name, iso_names):
    """iso_names: {lowercase country name: ISO code} from countries.json."""
    if name in NAME_TO_ISO:
        return NAME_TO_ISO[name]
    return iso_names.get(name.lower().replace("-", " "))
