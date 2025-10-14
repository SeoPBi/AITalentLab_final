from langchain.agents import Tool, initialize_agent, AgentType

def build_agent(llm, tools, memory=None):
    return initialize_agent(
        tools=tools, llm=llm,
        agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
        memory=memory, verbose=False
    )

def run_agent(agent, query: str) -> str:
    out = agent.invoke({"input": query})
    return out["output"]
