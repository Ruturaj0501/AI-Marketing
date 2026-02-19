import os
from dotenv import load_dotenv

# 1. Models & Embeddings
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI

# 2. Vector Store
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

# 3. Memory & Chains
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_classic.chains import create_history_aware_retriever, create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory
from langsmith import traceable

load_dotenv()

# --- CONFIG ---
VECTOR_DB_PATH = "./chroma_db"
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"

session_store = {}

def get_session_history(session_id: str):
    if session_id not in session_store:
        session_store[session_id] = ChatMessageHistory()
    return session_store[session_id]

# --- 1. EMBEDDING FUNCTION ---
def get_embedding_function():
    return HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL_NAME,
        model_kwargs={'device': 'cpu'}
    )

# --- 2. VECTOR STORE & RETRIEVER ---
def get_vectorstore():
    return Chroma(
        persist_directory=VECTOR_DB_PATH,
        embedding_function=get_embedding_function()
    )


def get_chat_chain():
    """
    Creates the full RAG chain with memory.
    LangSmith automatically traces this because TRACING_V2 is set in .env.
    """
    llm = ChatGoogleGenerativeAI(model="gemini-flash-latest", temperature=0.3)
    vectorstore = get_vectorstore()
    retriever = vectorstore.as_retriever()

    # A. Contextualize Question (Rephrase user query based on history)
    contextualize_q_system_prompt = (
    "Rewrite the latest user question into a standalone, retrieval-optimized query. "
    "Use chat history to resolve references and missing context. "
    "Preserve brand names, products, campaign terms, and marketing intent exactly. "
    "Keep the query concise but specific for semantic search. "
    "Do NOT answer the question. "
    "Return ONLY the rewritten query."
    )

    
    contextualize_q_prompt = ChatPromptTemplate.from_messages([
        ("system", contextualize_q_system_prompt),
        ("placeholder", "{chat_history}"),
        ("human", "{input}"),
    ])
    
    history_aware_retriever = create_history_aware_retriever(
        llm, retriever, contextualize_q_prompt
    )

    
    qa_system_prompt = (
    "You are AdFlow, a senior AI marketing strategist. "
    "Use ONLY the retrieved context to answer the user question. "
    "Prioritize brand-specific details, strategy insights, and marketing relevance. "
    "If the context does not contain the answer, clearly say you don't know. "
    "Do not hallucinate or add external knowledge. "
    "Respond clearly and concisely (max 3 sentences)."
    "\n\n"
    "{context}"
    )

    
    qa_prompt = ChatPromptTemplate.from_messages([
        ("system", qa_system_prompt),
        ("placeholder", "{chat_history}"),
        ("human", "{input}"),
    ])
    
    question_answer_chain = create_stuff_documents_chain(llm, qa_prompt)
    
    rag_chain = create_retrieval_chain(history_aware_retriever, question_answer_chain)


    conversational_rag_chain = RunnableWithMessageHistory(
        rag_chain,
        get_session_history,  # This function fetches the correct history for the ID
        input_messages_key="input",
        history_messages_key="chat_history",
        output_messages_key="answer",
    )
    
    return conversational_rag_chain

@traceable(name="Vector_DB_Indexing", run_type="tool")
async def process_and_store_document(text: str, filename: str):
    # ... (Keep your chunking/storing code from the previous turn here) ...
    # Re-paste the 'process_and_store_document' function from our last conversation
    # just ensuring it uses 'get_embedding_function()' from above.
    pass