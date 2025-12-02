"""
Retriever service for querying the knowledge base and generating answers
"""
from typing import Dict, Any, List
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

from app.utils.config import (
    OPENAI_API_KEY, OPENAI_MODEL, OPENAI_TEMPERATURE, 
    OPENAI_MAX_TOKENS, MAX_RETRIEVAL_RESULTS
)
from app.services.embedder import embedder_service

class RetrieverService:
    """Service for retrieving information and generating answers"""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            openai_api_key=OPENAI_API_KEY,
            model_name=OPENAI_MODEL,
            temperature=OPENAI_TEMPERATURE,
            max_tokens=OPENAI_MAX_TOKENS
        )
        
        # Custom prompt template
        self.prompt_template = """
You are a helpful assistant. Use contextonly the provided context to answer the question.

Context:
{context}

Question:
{question}

Instructions:
- Answer based solely on the provided context
- If the answer cannot be found in the context, reply: "I couldn't find relevant information in the uploaded data."
- Be concise and accurate
- If multiple sources contain relevant information, synthesize them in your response

Answer:"""
        
        self.prompt = PromptTemplate(
            template=self.prompt_template,
            input_variables=["context", "question"]
        )
        
        self.qa_chain = None
    
    def _setup_qa_chain(self):
        """Set up the Question-Answering chain using modern LangChain"""
        try:
            vectorstore = embedder_service.get_vectorstore()
            
            if vectorstore is None:
                raise Exception("Vector store not initialized. Please upload documents first.")
            
            # Create retriever
            retriever = vectorstore.as_retriever(
                search_kwargs={"k": MAX_RETRIEVAL_RESULTS}
            )


            print(f"retriever: {retriever}")
            # Create RAG chain using LCEL (LangChain Expression Language)
            def format_docs(docs):
                return "\n\n".join(doc.page_content for doc in docs)
            
            self.qa_chain = (
                {"context": retriever , "question": RunnablePassthrough()}
                | self.prompt
                | self.llm
                | StrOutputParser()
            )
            
            # Store retriever for source document retrieval
            self.retriever = retriever
            
            print("✅ QA Chain set up successfully!")
            
        except Exception as e:
            print(f"❌ Error setting up QA chain: {str(e)}")
            raise e
    
    async def query_knowledge_base(self, query: str) -> Dict[str, Any]:
        """Query the knowledge base and return an answer"""
        try:
            # Set up QA chain if not already done
            if self.qa_chain is None:
                self._setup_qa_chain()
            
            print(f"🤔 Processing query: {query}")
            print("🔍 Searching for relevant information...")
            
            # Get answer from QA chain
            answer = self.qa_chain.invoke(query)
            
            # Get source documents separately using the retriever
            source_documents = self.retriever.invoke(query)
            
            # Extract source information
            sources = []
            seen_files = set()
            
            for doc in source_documents:
                source_file = doc.metadata.get("source_file", "Unknown")
                if source_file not in seen_files:
                    sources.append({
                        "file": source_file,
                        "file_type": doc.metadata.get("file_type", "unknown"),
                        "relevance_score": getattr(doc, 'relevance_score', None)
                    })
                    seen_files.add(source_file)
            
            print(f"🤖 Generated answer based on {len(source_documents)} document chunks")
            print(f"📚 Sources: {len(sources)} files")
            
            return {
                "status": "success",
                "answer": answer,
                "sources": sources,
                "query": query,
                "chunks_used": len(source_documents)
            }
            
        except Exception as e:
            print(f"❌ Error processing query: {str(e)}")
            return {
                "status": "error",
                "answer": f"I encountered an error while processing your query: {str(e)}",
                "sources": [],
                "query": query,
                "chunks_used": 0
            }
    
    def get_knowledge_base_stats(self) -> Dict[str, Any]:
        """Get statistics about the knowledge base"""
        try:
            vectorstore = embedder_service.get_vectorstore()
            processed_files_info = embedder_service.get_processed_files_info()
            
            # Get document count from vectorstore
            doc_count = 0
            try:
                if vectorstore and hasattr(vectorstore, '_collection'):
                    doc_count = vectorstore._collection.count()
            except:
                doc_count = 0
            
            return {
                "status": "success",
                "total_documents": doc_count,
                "processed_files": processed_files_info["total_files"],
                "successful_files": processed_files_info["successful_files"],
                "failed_files": processed_files_info["failed_files"],
                "ready_for_queries": doc_count > 0
            }
            
        except Exception as e:
            return {
                "status": "error",
                "message": f"Error getting knowledge base stats: {str(e)}"
            }

# Global retriever service instance
retriever_service = RetrieverService()
