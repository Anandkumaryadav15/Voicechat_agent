from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Pinecone
from pinecone import Pinecone as PineconeClient
from app.core.config import settings
from app.core.logger import logger

class RAGService:
    def __init__(self):
        self.api_key = settings.pinecone_api_key
        self.environment = settings.pinecone_environment
        self.index_name = "voicebot-knowledge"
        
        self.vectorstore = None
        self._init_vectordb()

    def _init_vectordb(self):
        if not self.api_key:
            logger.warning("Pinecone API key not set. RAG is disabled.")
            return

        try:
            pc = PineconeClient(api_key=self.api_key)
            # Create an embeddings model 
            # Note: you still need OPENAI_API_KEY
            embeddings = OpenAIEmbeddings(openai_api_key=settings.openai_api_key)
            
            # Initialize connection to the index
            self.vectorstore = Pinecone.from_existing_index(
                index_name=self.index_name,
                embedding=embeddings
            )
            logger.info("Successfully connected to Pinecone Vector DB.")
        except Exception as e:
            logger.error(f"Failed to initialize Pinecone: {e}")

    def query(self, query_text: str, top_k: int = 3):
        if not self.vectorstore:
            return "Knowledge base is offline."
            
        try:
            docs = self.vectorstore.similarity_search(query_text, k=top_k)
            return "\n".join([doc.page_content for doc in docs])
        except Exception as e:
            logger.error(f"RAG query failed: {e}")
            return "Failed to retrieve information."
