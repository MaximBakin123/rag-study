from langchain_core.tools import tool
from database import view_rooms, view_reviews, book_room, write_reviews
from model import Book_room_function, Write_review_function

@tool
async def view_room_function() -> str:
    """Посмотреть список всех свободных номеров в отеле и их цены."""
    print("ии вызвал функцию view_room_function")
    return await view_rooms()

@tool
async def view_reviews_function() -> str:
    """Посмотреть все отзывы гостей об отеле."""
    print("ии вызвал функцию view_reviews_function")
    return await view_reviews()

@tool(args_schema=Book_room_function)
async def book_room_function(number_hotel: int, username: str, user_phone_number: str, number_nights: int) -> str:
    """Забронировать свободный номер в отеле. Вызывай только когда известны номер, имя, телефон и количество ночей."""
    print("ии вызвал функцию book_room_function")
    return await book_room(number_hotel, username, user_phone_number, number_nights)

@tool(args_schema=Write_review_function)
async def write_reviews_function(number_review: int, text_review: str) -> str:
    """Сохранить новый отзыв гостя с оценкой от 1 до 5 и текстом."""
    from graph import text_correction_main
    print("ии вызвал функцию write_reviews_function")
    function_text_correction = await text_correction_main(number_review, text_review)
    return await write_reviews(number_review, function_text_correction)

TOOLS = [
    view_room_function,
    view_reviews_function,
    book_room_function,
    write_reviews_function
]
