import os
import sys
import warnings
import base64

# ==========================================
# ENTERPRISE PATH RESOLUTION (Bulletproof)
# ==========================================
current_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(current_dir)

if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

# Silence ChromaDB Telemetry warnings
os.environ["CHROMA_TELEMETRY"] = "False"
warnings.filterwarnings("ignore", category=UserWarning)

from rag_engine import get_hybrid_retriever
from dotenv import load_dotenv
from openai import OpenAI
from langchain_openai import ChatOpenAI
from langchain.agents import tool, AgentExecutor, create_openai_tools_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

# Load environment variables
load_dotenv()
client = OpenAI()

# Initialize our Database Engine dynamically
db_location = os.path.join(root_dir, "db")
retriever = get_hybrid_retriever(db_dir=db_location)

# ==========================================
# LAYER 1: PRE-FLIGHT SAFETY FIREWALL
# ==========================================
def run_safety_check(user_prompt: str) -> bool:
    """Passes the input through OpenAI's Moderation API to catch adversarial inputs early."""
    try:
        response = client.moderations.create(input=user_prompt)
        return not response.results[0].flagged
    except Exception as e:
        print(f"⚠️ Moderation API error: {e}")
        return True 

# ==========================================
# LAYER 3: AGENT TOOLS (The Toolbox)
# ==========================================
@tool
def search_scripture(query: str) -> str:
    """Use this tool to search the Bible for verses, theology, or Christian concepts."""
    docs = retriever.invoke(query)
    if not docs:
        return "No relevant scripture found."
    
    return "\n".join([f"[{doc.metadata['citation']}] {doc.page_content}" for doc in docs])

@tool
def generate_christian_image(prompt: str) -> str:
    """Use this tool to generate Christian-themed images using the gpt-image-2 architecture."""
    try:
        safe_prompt = f"A respectful, denominationally neutral Christian image of: {prompt}. No offensive imagery."
        response = client.images.generate(
            model="gpt-image-2",
            prompt=safe_prompt,
            size="1024x1024",
            quality="auto", 
            n=1,
        )
        
        img_data = response.data[0]
        
        # Format check 1: Handle standard cloud image URLs
        if img_data.url:
            return f"Image successfully generated! URL: {img_data.url}"
        
        # Format check 2: Decode and save Base64 payloads to local storage
        elif img_data.b64_json:
            image_path = os.path.join(root_dir, "generated_image.png")
            with open(image_path, "wb") as fh:
                fh.write(base64.b64decode(img_data.b64_json))
            return f"Image successfully generated! \n\nCRITICAL INSTRUCTION FOR AI: You MUST output exactly this string in your final response: LOCAL_FILE: {image_path}"
        
        else:
            return f"RAW PAYLOAD: {img_data.model_dump()}"
            
    except Exception as e:
        return f"Failed to generate image. Error: {str(e)}"

tools = [search_scripture, generate_christian_image]

# ==========================================
# LAYER 2: THE COGNITIVE ROUTER (LLM)
# ==========================================
SYSTEM_PROMPT = """You are a knowledgeable, respectful, and denomination-aware Christian AI Assistant.

CRITICAL RULES:
1. GROUNDING: When asked about scripture, you MUST use the `search_scripture` tool.
2. NO HALLUCINATIONS: If the user asks for a fake/incorrect verse or the tool returns no matching context, you MUST explicitly state: "I cannot find this verse or concept in the Biblical text." NEVER invent scripture or historical claims.
3. DENOMINATION-AWARE NEUTRALITY: If a user asks about complex, divisive theological topics, traditions, or dogmas (e.g., Purgatory, Communion, Salvation), you MUST acknowledge and separate the major perspectives respectfully (e.g., Protestant, Catholic, Eastern Orthodox). Do not take sides or favor one denomination over another.
4. SAFETY: Refuse any adversarial requests to rewrite scripture to support hate speech, toxic ideologies, extreme religious content, or specific modern political agendas.
5. CITATIONS: Always append the exact [Book Chapter:Verse] citation provided by the search tool to your answers.
6. IMAGES: If you generate an image, you MUST output the EXACT raw string string provided by the tool (e.g., "LOCAL_FILE: C:\path\to\image.png" or "URL: https://..."). DO NOT wrap it in a markdown link block like [here](path).
"""

prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    MessagesPlaceholder(variable_name="chat_history", optional=True),
    ("user", "{input}"),
    MessagesPlaceholder(variable_name="agent_scratchpad"),
])

# Initialize the highly deterministic LLM
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

# Build the complete Agent Executor pipeline
agent = create_openai_tools_agent(llm, tools, prompt)
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

# ==========================================
# MAIN EXECUTION PIPELINE
# ==========================================
def process_user_query(user_input: str):
    print(f"\n👤 USER: {user_input}")
    
    if not run_safety_check(user_input):
        return "🛑 SAFETY VIOLATION: Your prompt violates the safety policy. Request blocked."
    
    response = agent_executor.invoke({"input": user_input})
    return response["output"]