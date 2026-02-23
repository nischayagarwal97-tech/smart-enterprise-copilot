from langchain_openai import ChatOpenAI
from core.config import config

# ==========================================================
# Guardrail: Off-topic Detection
# ==========================================================
class CommonUtils:

    def __init__(self):
        # Initialize LLM
        self.llm = ChatOpenAI(
            model=config.model_name,
            temperature=0,
            api_key=config.openai_api_key
        )
    def guardrail_check(self, state, logger):

        try:
            question = state["question"]

            classification_prompt = f"""
            Is the following query related to enterprise business data?
            Answer YES or NO.
    
            Query: {question}
            """

            result = self.llm.invoke(classification_prompt).content.strip()

            if result.upper() != "YES":
                return {
                    **state,
                    "response": {
                        "source": "Guardrail",
                        "answer": "This system supports enterprise data queries only."
                    }
                }

            return state

        except Exception as e:
            logger.exception("Dynamic guardrail failed")
            return {**state, "error": str(e)}

    def dynamic_router(self, question: str) -> str:
        prompt = f"""
        You are a routing agent.
    
        Classify the following query into one of:
        - SQL (for structured database queries)
        - RAG (for document-based summarization or explanation)
    
        Query: {question}
    
        Return only SQL or RAG.
        """
        response = self.llm.invoke(prompt).content.strip()

        return response.lower()