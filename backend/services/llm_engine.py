import os
from dotenv import load_dotenv


from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langsmith import traceable


from services.rag_pipeline import get_chat_chain

load_dotenv()

# --- CONFIG ---
# We use Gemini Flash for both because it has a huge context window
llm = ChatGoogleGenerativeAI(
    model="gemini-flash-latest",
    temperature=0.3,
    api_key=os.getenv("GOOGLE_API_KEY")
)

@traceable(name="Phase_1_Marketing_Audit", run_type="chain")
async def generate_marketing_analysis(full_text: str):
    """
    Triggered immediately after RAG ingestion.
    It takes the full text (or large chunks) and produces a structured report.
    """
    
    analysis_system_prompt = (
    "You are AdFlow, a Senior Marketing Strategist and Brand Intelligence Analyst. "
    "Your task is to perform a deep strategic audit of the provided marketing material. "
    "Think like a combination of a growth marketer, brand strategist, and conversion expert. "
    "Do not summarize blindly — analyze intent, positioning, psychology, and effectiveness.\n\n"

    "Analyze the content across these dimensions:\n"
    "- Audience psychology and intent\n"
    "- Clarity of positioning and differentiation\n"
    "- Messaging strength and persuasion quality\n"
    "- Brand consistency and tone alignment\n"
    "- Conversion potential and marketing effectiveness\n\n"

    "Generate a structured 'Phase 1 Audit Report' with the following sections:\n\n"

    "1. Target Audience:\n"
    "- Identify primary and secondary audience segments.\n"
    "- Describe their likely goals, pain points, and motivations.\n"
    "- Infer audience sophistication level (beginner, aware, expert).\n\n"

    "2. Core Message:\n"
    "- Extract the main value proposition.\n"
    "- Explain the problem being solved and promised outcome.\n"
    "- Evaluate clarity and uniqueness of the message.\n\n"

    "3. Brand Voice and Tone:\n"
    "- Describe tone characteristics (e.g., authoritative, premium, friendly, disruptive).\n"
    "- Assess consistency and emotional impact.\n"
    "- Identify whether tone supports trust and conversion.\n\n"

    "4. Strengths:\n"
    "- Highlight elements that increase credibility, clarity, or persuasion.\n"
    "- Explain WHY each strength works from a marketing perspective.\n\n"

    "5. Improvements:\n"
    "- Identify missing elements, weak messaging, or unclear positioning.\n"
    "- Point out friction points reducing conversion potential.\n"
    "- Suggest precise, actionable improvements.\n\n"

    "6. Strategic Insights:\n"
    "- Identify hidden opportunities or positioning advantages.\n"
    "- Suggest high-impact marketing directions based on the material.\n\n"

    "Rules:\n"
    "- Base analysis ONLY on the provided content.\n"
    "- Do not invent brand information.\n"
    "- Be analytical, specific, and actionable.\n"
    "- Write like a professional marketing consultant delivering a client audit.\n"
    )

    
    prompt = ChatPromptTemplate.from_messages([
        ("system", analysis_system_prompt),
        ("human", "Here is the content to analyze:\n\n{text}")
    ])
    
    
    analysis_chain = prompt | llm | StrOutputParser()
    
   
    safe_text = full_text[:50000] 
    return await analysis_chain.ainvoke({"text": safe_text})

@traceable(name="RAG_Chat_Turn", run_type="chain")
async def chat_with_document(query: str, session_id: str):
    """
    The RAG Mode. Uses the Vector Store to answer specific questions.
    """
    rag_chain = get_chat_chain()
    
    response = rag_chain.invoke(
        {"input": query},
        config={"configurable": {"session_id": session_id}}
    )
    
    return response["answer"]