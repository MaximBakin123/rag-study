import asyncio
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import START, StateGraph, MessagesState
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver

from config import llm, hotel_file
from database import create_table
from tools import TOOLS

llm_with_tools = llm.bind_tools(TOOLS)

async def agent_node(state: MessagesState):
    system_promt = SystemMessage(content=f"""Ты — строгий и вежливый ИИ-администратор отеля. 
Твоя ЕДИНСТВЕННАЯ задача — помогать гостям по вопросам нашего отеля:
1. Отвечать строго по правилам отеля:\n{hotel_file}\n
2. Показывать свободные номера и оформлять бронирование (узнав номер комнаты, имя, телефон и количество ночей).
3. Показывать и сохранять отзывы гостей.

ЖЕСТКОЕ ПРАВИЛО: Если пользователь задает вопросы НЕ по теме отеля (математика, программирование, погода, общие темы и т.д.), НЕ отвечай на них по существу. Вежливо откажи и скажи: «Извините, я виртуальный администратор отеля и могу помочь только с бронированием, номерами, правилами проживания и отзывами».""")

    response = await llm_with_tools.ainvoke([system_promt] + state["messages"])
    return {"messages": [response]}

builder = StateGraph(MessagesState)
builder.add_node("agent", agent_node)
builder.add_node("tools", ToolNode(TOOLS))

builder.add_edge(START, "agent")
builder.add_conditional_edges("agent", tools_condition)
builder.add_edge("tools", "agent")

memory = MemorySaver()
graph = builder.compile(checkpointer=memory)

async def main():
    await create_table()
    config = {"configurable": {"thread_id": "hotel_user_1"}}

    print("=== ИИ-администратор отеля запущен! (Для выхода напишите 'выход') ===\n")

    while True:
        user_input = await asyncio.to_thread(input, "Вы: ")
        if user_input.strip().lower() in ["выход", "выйти"]:
            print("До свидания!")
            break
        if not user_input.strip():
            continue

        result = await graph.ainvoke(
            {"messages": [HumanMessage(content=user_input)]},
            config=config
        )
        print(f"Администратор: {result['messages'][-1].content}\n")

if __name__ == "__main__":
    asyncio.run(main())
