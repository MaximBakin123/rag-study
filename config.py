import os
from dotenv import load_dotenv
from langchain_gigachat import GigaChat

load_dotenv()
create_key = os.getenv("key")

llm = GigaChat(
    credentials=create_key,
    scope="GIGACHAT_API_PERS",
    verify_ssl_certs=False,
    model="GigaChat-2",
    temperature=0.6
)

def read_file(file_path: str = "rules.md") -> str:
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return "Правила отеля временно недоступны."

hotel_file = read_file("rules.md")

DB_NAME = "hotel.db"
ROOMS_TABLE = "rooms"
REVIEWS_TABLE = "reviews"
