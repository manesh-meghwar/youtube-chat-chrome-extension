from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from youtube_transcript_api import YouTubeTranscriptApi
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableParallel, RunnablePassthrough, RunnableLambda
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv

load_dotenv()
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

vector_store = None

class VideoRequest(BaseModel):
    video_id: str

class ChatRequest(BaseModel):
    question: str

@app.post("/api/process")
async def process_video(req: VideoRequest):
    global vector_store
    try:
        transcript_list = YouTubeTranscriptApi.get_transcript(req.video_id, languages=["en", "hi"])
        transcript = " ".join(chunk["text"] for chunk in transcript_list)
        
        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        chunks = splitter.create_documents([transcript])
        
        embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
        vector_store = FAISS.from_documents(chunks, embeddings)
        return {"message": "Video loaded successfully!"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat")
async def chat(req: ChatRequest):
    global vector_store
    if not vector_store:
        raise HTTPException(status_code=400, detail="No video loaded.")
        
    retriever = vector_store.as_retriever(search_kwargs={"k": 4})
    llm = ChatGroq(model="llama3-8b-8192", temperature=0.2)
    
    prompt = PromptTemplate(
        template="Answer ONLY from the context: {context}\nQuestion: {question}",
        input_variables=['context', 'question']
    )
    
    def format_docs(docs):
        return "\n\n".join(doc.page_content for doc in docs)

    chain = RunnableParallel({
        "context": retriever | RunnableLambda(format_docs), 
        "question": RunnablePassthrough()
    }) | prompt | llm | StrOutputParser()
    
    response = chain.invoke(req.question)
    return {"answer": response}