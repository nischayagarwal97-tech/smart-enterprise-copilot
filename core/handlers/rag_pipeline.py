"""
enterprise_rag_pipeline.py

Enterprise-Grade Unstructured Data RAG
Implements:
- Multi-document ingestion
- PDF + Text support
- Recursive + metadata chunking
- Embedding abstraction
- FAISS persistence
- Custom prompt
- Source citations
- Logging & observability
"""

import os
import logging
from typing import Dict, Any

from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.document_loaders import TextLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import PromptTemplate
from langchain_classic.chains import RetrievalQA
from core.evaluation.observability import langfuse

from core.config import config


# ==========================================
# Logger Setup
# ==========================================

logger = logging.getLogger("enterprise_copilot")
logger.setLevel(logging.INFO)


# ==========================================
# Enterprise RAG Class
# ==========================================

class EnterpriseRAG:

    def __init__(self):

        logger.info("Initializing Enterprise RAG Pipeline")

        # Initialize LLM
        self.llm = ChatOpenAI(
            model=config.model_name,
            temperature=0,
            api_key=config.openai_api_key
        )

        # Initialize embedding model
        self.embeddings = OpenAIEmbeddings(
            api_key=config.openai_api_key
        )

        # Load documents
        self.documents = self._load_documents("reports")

        # Chunk documents
        self.chunks = self._chunk_documents(self.documents)

        # Build / Load Vector Store
        self.vectorstore = self._initialize_vectorstore(self.chunks)

        # Create Retriever
        self.retriever = self.vectorstore.as_retriever(
            search_kwargs={
                "k": config.top_k
            }
        )

        # Custom Prompt Template
        self.prompt = PromptTemplate(
            input_variables=["context", "question"],
            template="""
                        You are an enterprise AI assistant.
                        
                        Use ONLY the provided context to answer.
                        
                        Context:
                        {context}
                        
                        Question:
                        {question}
                        
                        Guidelines:
                        - If answer not found, say "Information not available."
                        - Provide concise answer.
                        - Cite relevant source file names.
                        
                        Answer:
                    """
        )

        # Create Retrieval Chain
        self.qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            retriever=self.retriever,
            chain_type="stuff",
            return_source_documents=True,
            chain_type_kwargs={"prompt": self.prompt}
        )

    # ==========================================
    # Document Loading
    # ==========================================

    @staticmethod
    def _load_documents(folder_path: str):

        logger.info("Loading documents from folder")

        documents = []

        for file in os.listdir(folder_path):

            file_path = os.path.join(folder_path, file)

            if file.endswith(".txt"):
                loader = TextLoader(file_path)
                documents.extend(loader.load())

            elif file.endswith(".pdf"):
                loader = PyPDFLoader(file_path)
                documents.extend(loader.load())

        logger.info(f"Loaded {len(documents)} documents")
        return documents

    # ==========================================
    # Chunking Strategy
    # ==========================================

    @staticmethod
    def _chunk_documents(documents):

        logger.info("Chunking documents")

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=100
        )

        chunks = splitter.split_documents(documents)

        logger.info(f"Created {len(chunks)} chunks")

        return chunks

    # ==========================================
    # Vector Store Initialization
    # ==========================================

    def _initialize_vectorstore(self, chunks):

        index_path = "vector_index"

        if os.path.exists(index_path):
            logger.info("Loading existing FAISS index")
            return FAISS.load_local(
                index_path,
                self.embeddings,
                allow_dangerous_deserialization=True
            )

        logger.info("Creating new FAISS index")
        vectorstore = FAISS.from_documents(chunks, self.embeddings)

        vectorstore.save_local(index_path)

        return vectorstore

    # ==========================================
    # Public RAG Method
    # ==========================================

    def run(self, question: str) -> Dict[str, Any]:

        with langfuse.trace(name="RAG Agent") as trace:
            trace.update(input={"question": question})

            result = self.qa_chain.invoke({"query": question})

            answer = result["result"]

            sources = list({
                doc.metadata.get("source", "Unknown")
                for doc in result["source_documents"]
            })

            trace.update(output={
                "answer": answer,
                "sources": sources
            })

            return {
                "source": "Unstructured RAG",
                "answer": answer,
                "sources": sources
            }
