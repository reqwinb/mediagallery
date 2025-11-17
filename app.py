from fastapi import FastAPI, Request, Form, UploadFile, File, Depends, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
import os
import shutil
from pathlib import Path

from models import MediaItem, Review, get_db
from crud import create_sample_data

app = FastAPI(title="Media Gallery")

# Настройка путей
BASE_DIR = Path(__file__).parent
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")

# Создаем директории для загрузки
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)
(UPLOAD_DIR / "images").mkdir(exist_ok=True)
(UPLOAD_DIR / "documents").mkdir(exist_ok=True)

@app.get("/")
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/photos")
async def photos(request: Request, db: Session = Depends(get_db)):
    images = db.query(MediaItem).filter(MediaItem.file_type == "image").all()
    return templates.TemplateResponse("photos.html", {
        "request": request,
        "images": images
    })

@app.get("/documents")
async def documents(request: Request, db: Session = Depends(get_db)):
    docs = db.query(MediaItem).filter(MediaItem.file_type == "document").all()
    return templates.TemplateResponse("documents.html", {
        "request": request,
        "documents": docs
    })

@app.get("/reviews")
async def reviews(request: Request, db: Session = Depends(get_db)):
    reviews = db.query(Review).all()
    return templates.TemplateResponse("reviews.html", {
        "request": request,
        "reviews": reviews
    })

@app.post("/upload/")
async def upload_file(
    file: UploadFile = File(...),
    title: str = Form(...),
    description: str = Form(""),
    file_type: str = Form(...),
    db: Session = Depends(get_db)
):
    # Определяем директорию для сохранения
    if file_type == "image":
        save_dir = UPLOAD_DIR / "images"
    else:
        save_dir = UPLOAD_DIR / "documents"
    
    # Сохраняем файл
    file_path = save_dir / file.filename
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Сохраняем в базу данных
    media_item = MediaItem(
        title=title,
        description=description,
        filename=file.filename,
        file_type=file_type
    )
    db.add(media_item)
    db.commit()
    
    return RedirectResponse(url=f"/{file_type}s", status_code=303)

@app.post("/add_review")
async def add_review(
    author: str = Form(...),
    content: str = Form(...),
    rating: int = Form(...),
    db: Session = Depends(get_db)
):
    review = Review(
        author=author,
        content=content,
        rating=rating
    )
    db.add(review)
    db.commit()
    return RedirectResponse(url="/reviews", status_code=303)

@app.post("/delete_media/{item_id}")
async def delete_media(item_id: int, db: Session = Depends(get_db)):
    item = db.query(MediaItem).filter(MediaItem.id == item_id).first()
    if item:
        # Удаляем файл
        if item.file_type == "image":
            file_path = UPLOAD_DIR / "images" / item.filename
        else:
            file_path = UPLOAD_DIR / "documents" / item.filename
        
        if file_path.exists():
            file_path.unlink()
        
        # Удаляем из базы
        db.delete(item)
        db.commit()
    
    return RedirectResponse(url=f"/{item.file_type}s", status_code=303)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)