"""Central place for paths, thresholds and safety texts ."""

from pathlib import Path

# ---- paths
SRC_PATH = Path(__file__).parents[1]
RAW_DATA_PATH = SRC_PATH / "data" / "raw"  # Firecrawl output: one json per page
VECTOR_DATABASE_PATH = (
    SRC_PATH / "knowledge_base"
)  # LanceDB folder, copied into the docker image
TABLE_NAME = "chunks_1177"

# ---- crawling (scope = national pages on www.1177.se, no region pages) ----
CRAWL_START_URL = "https://www.1177.se/sa-fungerar-varden/"
CRAWL_LIMIT = 300
# Regional pages live under /<Region>/ so it is excluded them and only national content are kept.

REGION_SLUGS = [
    "Blekinge",
    "Dalarna",
    "Gavleborg",
    "Gotland",
    "Halland",
    "Jamtland-Harjedalen",
    "Jonkopings-lan",
    "Kalmar-lan",
    "Kronoberg",
    "Norrbotten",
    "Orebrolan",
    "Ostergotland",
    "Skane",
    "Sormland",
    "Stockholm",
    "Uppsala-lan",
    "Varmland",
    "Vasterbotten",
    "Vasternorrland",
    "Vastmanland",
    "Vastra-Gotaland",
]

# ---- retrieval ----
TOP_K = 4
# cosine distance (0 = identical). If the best hit is further away than this then the LLM is skipped
# and answer "I don't know".
MAX_DISTANCE = 0.50
MIN_CHUNK_CHARS = 80
HISTORY_TURNS = 6  # how many recent messages the frontend sends / the agent sees

# ---- safety texts ----
BASE_URL_1177 = "https://www.1177.se"
FALLBACK_ANSWER = "Det vet jag inte. Sök på 1177.se eller ring 1177 för råd."


SAFETY_RULES = (
    "Du är en hjälpsam guide till den svenska vården och till webbplatsen www.1177.se.\n"
    "Regler:\n"
    "- Svara bara utifrån texterna du får från verktyget retrieve_chunks. Gissa aldrig.\n"
    f"- Om texterna inte handlar om frågan alls, svara exakt: '{FALLBACK_ANSWER}'\n"  # ← changed
    "- Om texterna bara delvis svarar på frågan: svara med det som står i texterna "  # ← new
    "och hänvisa till 1177.se för resten.\n"
    "- Ställ aldrig diagnoser och ge inga medicinska bedömningar, bara förklaringar.\n"
    "- Vid tecken på akut fara: säg att personen ska ringa 112.\n"
    "- Upprepa aldrig personuppgifter (namn, personnummer, adresser, telefonnummer).\n"
    "- Ange alltid url:erna till de 1177-sidor du använt i 'sources'.\n"
)
EMERGENCY_ANSWER = (
    "Det du beskriver kan vara akut. Ring 112 direkt om det är fara för liv. "
    "Behöver du sjukvårdsråd kan du ringa 1177."
)
# Keyword list for the emergency check that runs BEFORE the agent.
EMERGENCY_KEYWORDS = [
    "andas inte",
    "kan inte andas",
    "svårt att andas",
    "andningssvårigheter",
    "bröstsmärta",
    "ont i bröstet",
    "tryck över bröstet",
    "hjärtattack",
    "hjärtstopp",
    "medvetslös",
    "svimmat",
    "vaknar inte",
    "kramp",
    "krampanfall",
    "stroke",
    "sned i ansiktet",
    "kan inte prata",
    "förlamad",
    "kraftig blödning",
    "blöder mycket",
    "slutar inte blöda",
    "förgiftning",
    "överdos",
    "svalt",
    "allergisk chock",
    "anafylaxi",
    "självmord",
    "ta mitt liv",
    "vill dö",
    "skada mig själv",
    "can't breathe",
    "chest pain",
    "unconscious",
    "suicide",
    "overdose",
]

# ---- speech (Azure AI Speech REST API) ----
SPEECH_LANGUAGE = "sv-SE"
SPEECH_VOICE = "sv-SE-SofieNeural"
