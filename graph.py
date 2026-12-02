from config import llm, hotel_file
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.graph import END, START, StateGraph, MessagesState
from model import Moderator

async def text_correction_in_review(state: MessagesState):
    system_promt = SystemMessage(
        content=f"""Тебе надо прочитать файл правил:\n{hotel_file}\n
Если есть нарушения или запрещенные слова в отзыве, выпиши их списком. Если нарушений нет, напиши тот же отзыв который написал 
человек."""
    )
    message = [system_promt] + state["messages"]
    response = await llm.ainvoke(message)
    return {"messages": [response]}

async def replacement_ban_word(state: MessagesState):
    user_review = state["messages"][0].content
    structured_llm = llm.with_structured_output(Moderator)

    system_promt = SystemMessage(
        content="""Верни исходный текст отзыва пользователя, заменив найденные запрещенные слова (маты, наркотики и тд) на ***. 
Если нарушений нет, верни исходный текст без изменений и лишних комментариев."""
    )
    message = [system_promt] + state["messages"] + [HumanMessage(content=user_review)]
    response: Moderator = await structured_llm.ainvoke(message)
    return {"messages": [HumanMessage(content=response.model_dump_json())]}

builder_text_correction = StateGraph(MessagesState)
builder_text_correction.add_node("text_correction_in_review", text_correction_in_review)
builder_text_correction.add_node("replacement_ban_word", replacement_ban_word)

builder_text_correction.add_edge(START, "text_correction_in_review")
builder_text_correction.add_edge("text_correction_in_review", "replacement_ban_word")
builder_text_correction.add_edge("replacement_ban_word", END)

graph_text_correction = builder_text_correction.compile()

async def text_correction_main(number_review: int, text_review: str):
    launch_graph = await graph_text_correction.ainvoke(
        {"messages": [HumanMessage(content=text_review)]}
    )

    response = launch_graph["messages"][-1].content
    data = Moderator.model_validate_json(response)

    print(f"\nОценка: {number_review}/5")

    if not data.has_violations:
        print(f"Ваш отзыв опубликован без изменений: {data.clean_text}")
    else:
        print("--Вы нарушили правила, ваш отзыв был изменен--")
        print(data.clean_text)

    return data.clean_text
