from langchain_groq import ChatGroq
from langgraph.prebuilt import create_react_agent
from langchain.tools import tool

from app.core.config import settings
from app.core.logger import logger
from app.prompts.agent_prompts import SYSTEM_MESSAGE
from app.services.memory import MemoryService
from app.services.rag import RAGService

# Instantiate services
memory_service = MemoryService()
rag_service = RAGService()

# Define some Tools for the Agent
@tool
def search_knowledge_base(query: str) -> str:
    """Useful for searching the company knowledge base for factual information."""
    return rag_service.query(query)

tools = [search_knowledge_base]

class VoiceAgent:
    def __init__(self):
        # We replace ChatOpenAI with Groq for extreme low latency
        self.llm = ChatGroq(
            model="llama-3.1-70b-versatile",
            temperature=0.3,
            api_key=settings.groq_api_key
        )
        try:
            # create_react_agent returns a compiled graph
            self.agent_executor = create_react_agent(self.llm, tools=tools, state_modifier=SYSTEM_MESSAGE)
            logger.info("Voice Agent initialized successfully.")
        except Exception as e:
            logger.error(f"Failed to initialize Voice Agent: {e}")
            self.agent_executor = None

    async def generate_response(self, session_id: str, user_input: str) -> str:
        """
        Processes user text through the Langchain agent and returns the response.
        """
        if not self.agent_executor:
            return "Sorry, I am currently offline."

        history_obj = memory_service.get_session_history(session_id)
        chat_history = history_obj.messages
        
        try:
            # create_react_agent expects a state containing messages
            from langchain_core.messages import HumanMessage
            
            inputs = {"messages": chat_history + [HumanMessage(content=user_input)]}
            response = await self.agent_executor.ainvoke(inputs)
            
            output = response['messages'][-1].content
            
            # Save history (Langchain AgentExecutor does not do this automatically if we pass raw chat_history in dict)
            history_obj.add_user_message(user_input)
            history_obj.add_ai_message(output)
            
            return output
            
        except Exception as e:
            logger.error(f"Agent invocation failed: {e}")
            return "I'm having trouble processing that right now."
