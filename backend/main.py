from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware              # security bridge for Chrome Extensions and Python servers 
from pydantic import BaseModel                                  # for data validation
from youtube_transcript_api import YouTubeTranscriptApi         # Downloads the captions.
from langchain.text_splitter import RecursiveCharacterTextSplitter # split the transcript into small pieces
from langchain_huggingface import HuggingFaceEmbeddings         # Translates text into numbers (vectors).
from langchain_community.vectorstores import FAISS              # The local database that stores those numbers.
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate               # template your prompt to the model
from langchain_core.runnables import RunnableParallel, RunnablePassthrough, RunnableLambda 
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv

load_dotenv()
app = FastAPI()     # Initializes the server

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

# Endpoint the Chrome Extension calls when you click "Load Video" and it os "Data Ingestion" phase
@app.post("/api/process")
async def process_video(req: VideoRequest):
    global vector_store
    try:
        print(f"\n--- Starting processing for Video ID: {req.video_id} ---")

        # 1. Create an instance of the API
        ytt_api = YouTubeTranscriptApi()

        # 2. Use the new .fetch() method
        fetched_transcript = ytt_api.fetch(
            req.video_id, 
            languages=["en", "hi", "ur"]            # It tries English first, then Hindi, then Urdu.
        )

        # 3. Convert the new object format to text
        transcript = " ".join(snippet.text for snippet in fetched_transcript)
        print(f"✅ Transcript fetched! Characters: {len(transcript)}")
        
        # 2. Split Text
        print("Splitting text into chunks...")
        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        chunks = splitter.create_documents([transcript])
        
        # 3. Embed and Store
        print("Embedding chunks (this takes a few seconds)...")
        embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
        vector_store = FAISS.from_documents(chunks, embeddings)
        
        print("🎉 Video successfully loaded and saved to memory!")
        return {"message": "Video loaded successfully!"}
        
    except Exception as e:
        # This prints the exact error in your terminal so we can debug
        print(f"❌ ERROR IN BACKEND: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat")
async def chat(req: ChatRequest):
    global vector_store
    if not vector_store:
        raise HTTPException(status_code=400, detail="No video loaded.")
        
    retriever = vector_store.as_retriever(search_kwargs={"k": 4}) # it searches the vectors top 4 most relevant chunks of text related to your question.
    llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0.2)  # main model which basically answers your question based on the context it gets from the retriever.


    # The Rulebook. We are forcing the AI to answer ONLY based on the video transcript.
    prompt = PromptTemplate(
        template="Answer ONLY from the context: {context}\nQuestion: {question}",
        input_variables=['context', 'question']
    )

    # A helper function to format the retrieved documents into a single string.
    def format_docs(docs):
        return "\n\n".join(doc.page_content for doc in docs)

    # The Assembly Line (LangChain Expression Language).
    chain = RunnableParallel({
        "context": retriever | RunnableLambda(format_docs), 
        "question": RunnablePassthrough()
    }) | prompt | llm | StrOutputParser()

    # The Return Statement. This is what the API sends back to the Chrome Extension.
    response = chain.invoke(req.question)
    return {"answer": response}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)