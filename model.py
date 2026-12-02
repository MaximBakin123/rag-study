from pydantic import BaseModel, Field

class Book_room_function(BaseModel):
    """Схема данных для бронирования номера в отеле."""
    number_hotel: int = Field(description="Номер комнаты в отеле")
    username: str = Field(description="Имя гостя")
    user_phone_number: str = Field(description="Контактный номер телефона гостя")
    number_nights: int = Field(ge=1, description="Количество ночей проживания")

class Write_review_function(BaseModel):
    """Схема данных для добавления отзыва об отеле."""
    number_review: int = Field(ge=1, le=5, description="Оценка отеля от 1 до 5")
    text_review: str = Field(min_length=2, description="Текст отзыва гостя")

class Moderator(BaseModel):
    """Проверка отзыва на запрещенные слова и его очистка."""
    has_violations: bool = Field(description="пиши True если в сообщении есть маты, угрозы, реклама и тд, иначе False")
    clean_text: str = Field(description="пиши сам исправленный текст со *** ничего больше не надо дописывать")
