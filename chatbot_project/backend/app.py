from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.orm import sessionmaker, declarative_base
from datetime import datetime
from openai import OpenAI
import os
from dotenv import load_dotenv

# Загружаем API ключ
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Настройка базы данных SQLite
DATABASE_URL = "sqlite:///./database.db"
Base = declarative_base()
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)

class Message(Base):
    __tablename__ = "messages"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, index=True)
    sender = Column(String)
    text = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(bind=engine)

# FastAPI
app = FastAPI()

# Разрешаем CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    session_id: str
    message: str

# --- ЧАТ ---
@app.post("/chat/")
async def chat_endpoint(chat_data: ChatRequest):
    db = SessionLocal()

    # Сохраняем сообщение пользователя
    user_msg = Message(
        session_id=chat_data.session_id,
        sender="user",
        text=chat_data.message
    )
    db.add(user_msg)
    db.commit()

    # Загружаем историю
    history = db.query(Message).filter_by(session_id=chat_data.session_id).order_by(Message.timestamp).all()

    # Формируем историю для GPT
    conversation = [{"role": "system", "content": "You are a friendly AI chatbot."}]
    conversation += [{"role": msg.sender, "content": msg.text} for msg in history]

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=conversation
        )
        bot_reply = response.choices[0].message.content

        # Сохраняем ответ бота
        bot_msg = Message(
            session_id=chat_data.session_id,
            sender="assistant",
            text=bot_reply
        )
        db.add(bot_msg)
        db.commit()

        return {"answer": bot_reply}

    except Exception as e:
        return {"error": str(e)}

# --- ЗАГРУЗКА ФАЙЛОВ ---
@app.post("/upload/")
async def upload_file(file: UploadFile = File(...)):
    try:
        os.makedirs("uploads", exist_ok=True)
        file_path = os.path.join("uploads", file.filename)

        with open(file_path, "wb") as f:
            f.write(await file.read())

        return {"status": "success", "filename": file.filename}
    except Exception as e:
        return {"status": "error", "message": str(e)}

# --- ОЧИСТКА ИСТОРИИ ---
@app.delete("/clear/{session_id}")
def clear_history(session_id: str):
    db = SessionLocal()
    db.query(Message).filter_by(session_id=session_id).delete()
    db.commit()
    return {"status": "History cleared"}

# --- СКАЧИВАНИЕ ИСТОРИИ ---
@app.get("/download/{session_id}")
def download_chat_history(session_id: str):
    db = SessionLocal()
    history = db.query(Message).filter_by(session_id=session_id).order_by(Message.timestamp).all()

    file_path = f"chat_{session_id}.txt"
    with open(file_path, "w", encoding="utf-8") as f:
        for msg in history:
            f.write(f"[{msg.timestamp}] {msg.sender}: {msg.text}\n")

    return FileResponse(
        path=file_path,
        filename=f"chat_{session_id}.txt",
        media_type="text/plain"
    )

@app.get("/")
def home():
    return {"status": "Chatbot API is running!"}