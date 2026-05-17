from fastapi import FastAPI, HTTPException, Query, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, date
import os

from sqlalchemy import create_engine, Column, Integer, String, Boolean, Date, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, Session, relationship

# ─────────────────────────────────────────────
# Database Configuration
# ─────────────────────────────────────────────
SQLALCHEMY_DATABASE_URL = "sqlite:///./library.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# ─────────────────────────────────────────────
# SQLAlchemy Models (Database)
# ─────────────────────────────────────────────
class DBAuthor(Base):
    __tablename__ = "authors"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    bio = Column(String, nullable=True)
    books = relationship("DBBook", back_populates="author", cascade="all, delete-orphan")

class DBBook(Base):
    __tablename__ = "books"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    author_id = Column(Integer, ForeignKey("authors.id"))
    year = Column(Integer)
    genre = Column(String)
    available = Column(Boolean, default=True)
    
    author = relationship("DBAuthor", back_populates="books")
    loans = relationship("DBLoan", back_populates="book")

class DBMember(Base):
    __tablename__ = "members"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    joined_date = Column(Date, default=date.today)
    
    loans = relationship("DBLoan", back_populates="member")

class DBLoan(Base):
    __tablename__ = "loans"
    id = Column(Integer, primary_key=True, index=True)
    book_id = Column(Integer, ForeignKey("books.id"))
    member_id = Column(Integer, ForeignKey("members.id"))
    loan_date = Column(Date, default=date.today)
    return_date = Column(Date, nullable=True)
    
    book = relationship("DBBook", back_populates="loans")
    member = relationship("DBMember", back_populates="loans")

# Create tables
Base.metadata.create_all(bind=engine)

def seed_db():
    db = SessionLocal()
    try:
        if db.query(DBAuthor).count() == 0:
            a1 = DBAuthor(name="Abdulla Qodiriy", bio="O'zbek romanchiligi asoschisi")
            a2 = DBAuthor(name="Xudoyberdi To'xtaboyev", bio="Bolalar yozuvchisi")
            a3 = DBAuthor(name="George Orwell", bio="Ingliz yozuvchisi")
            db.add_all([a1, a2, a3])
            db.commit()
            
            b1 = DBBook(title="O'tkan kunlar", author_id=a1.id, year=1926, genre="Roman", available=True)
            b2 = DBBook(title="Sariq devni minib", author_id=a2.id, year=1968, genre="Ertak-qissa", available=True)
            b3 = DBBook(title="1984", author_id=a3.id, year=1949, genre="Fantastika", available=False)
            db.add_all([b1, b2, b3])
            db.commit()

            m1 = DBMember(name="Ali Valiyev", email="ali@example.com")
            m2 = DBMember(name="Vali Aliyev", email="vali@example.com")
            db.add_all([m1, m2])
            db.commit()

            l1 = DBLoan(book_id=b3.id, member_id=m1.id)
            db.add(l1)
            db.commit()
    finally:
        db.close()

seed_db()

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ─────────────────────────────────────────────
# Pydantic Models (API Validation)
# ─────────────────────────────────────────────
class AuthorBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    bio: Optional[str] = None

class AuthorCreate(AuthorBase):
    pass

class AuthorResponse(AuthorBase):
    id: int
    class Config:
        from_attributes = True

class BookBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    author_id: int
    year: int = Field(..., ge=1000, le=datetime.now().year)
    genre: str = Field(..., min_length=2, max_length=50)
    available: bool = True

class BookCreate(BookBase):
    pass

class BookUpdate(BaseModel):
    title: Optional[str] = None
    author_id: Optional[int] = None
    year: Optional[int] = None
    genre: Optional[str] = None
    available: Optional[bool] = None

class AvailabilityUpdate(BaseModel):
    available: bool

class BookResponse(BookBase):
    id: int
    author: AuthorResponse
    class Config:
        from_attributes = True

class MemberBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: str

class MemberCreate(MemberBase):
    pass

class MemberResponse(MemberBase):
    id: int
    joined_date: date
    class Config:
        from_attributes = True

class LoanCreate(BaseModel):
    book_id: int
    member_id: int

class LoanResponse(BaseModel):
    id: int
    book_id: int
    member_id: int
    loan_date: date
    return_date: Optional[date]
    book: BookResponse
    member: MemberResponse
    class Config:
        from_attributes = True

# ─────────────────────────────────────────────
# App configuration
# ─────────────────────────────────────────────
app = FastAPI(
    title="📚 Kutubxona REST API v2",
    description="REST tamoyillariga asoslangan kutubxona boshqaruv tizimi (SQLite + SQLAlchemy)",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────────
# 🏠 ROOT
# ─────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse, tags=["🏠 Asosiy"])
def root():
    html_path = os.path.join(os.path.dirname(__file__), "templates", "index.html")
    with open(html_path, "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

# ─────────────────────────────────────────────
# 🧑‍🏫 AUTHORS
# ─────────────────────────────────────────────
@app.get("/authors", response_model=List[AuthorResponse], tags=["🧑‍🏫 Mualliflar"])
def get_authors(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(DBAuthor).offset(skip).limit(limit).all()

@app.post("/authors", response_model=AuthorResponse, status_code=201, tags=["🧑‍🏫 Mualliflar"])
def create_author(author: AuthorCreate, db: Session = Depends(get_db)):
    db_author = DBAuthor(**author.model_dump())
    db.add(db_author)
    db.commit()
    db.refresh(db_author)
    return db_author

@app.delete("/authors/{author_id}", tags=["🧑‍🏫 Mualliflar"])
def delete_author(author_id: int, db: Session = Depends(get_db)):
    db_author = db.query(DBAuthor).filter(DBAuthor.id == author_id).first()
    if not db_author:
        raise HTTPException(status_code=404, detail="Muallif topilmadi")
    db.delete(db_author)
    db.commit()
    return {"message": "Muallif o'chirildi"}

# ─────────────────────────────────────────────
# 📖 BOOKS
# ─────────────────────────────────────────────
@app.get("/books", response_model=List[BookResponse], tags=["📚 Kitoblar"])
def get_all_books(
    genre: Optional[str] = Query(None, description="Janr bo'yicha filter"),
    available: Optional[bool] = Query(None, description="Holat bo'yicha filter"),
    search: Optional[str] = Query(None, description="Qidirish"),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    query = db.query(DBBook)
    if genre:
        query = query.filter(DBBook.genre.ilike(f"%{genre}%"))
    if available is not None:
        query = query.filter(DBBook.available == available)
    if search:
        query = query.join(DBAuthor).filter(
            (DBBook.title.ilike(f"%{search}%")) | 
            (DBAuthor.name.ilike(f"%{search}%"))
        )
    return query.offset(skip).limit(limit).all()

@app.get("/books/{book_id}", response_model=BookResponse, tags=["📚 Kitoblar"])
def get_book(book_id: int, db: Session = Depends(get_db)):
    book = db.query(DBBook).filter(DBBook.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Kitob topilmadi")
    return book

@app.post("/books", response_model=BookResponse, status_code=201, tags=["📚 Kitoblar"])
def create_book(book: BookCreate, db: Session = Depends(get_db)):
    author = db.query(DBAuthor).filter(DBAuthor.id == book.author_id).first()
    if not author:
        raise HTTPException(status_code=400, detail="Muallif topilmadi")
    
    db_book = DBBook(**book.model_dump())
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book

@app.put("/books/{book_id}", response_model=BookResponse, tags=["📚 Kitoblar"])
def update_book(book_id: int, update_data: BookUpdate, db: Session = Depends(get_db)):
    db_book = db.query(DBBook).filter(DBBook.id == book_id).first()
    if not db_book:
        raise HTTPException(status_code=404, detail="Kitob topilmadi")
    
    update_dict = update_data.model_dump(exclude_unset=True)
    if "author_id" in update_dict:
        author = db.query(DBAuthor).filter(DBAuthor.id == update_dict["author_id"]).first()
        if not author:
            raise HTTPException(status_code=400, detail="Muallif topilmadi")

    for key, value in update_dict.items():
        setattr(db_book, key, value)
    
    db.commit()
    db.refresh(db_book)
    return db_book

@app.patch("/books/{book_id}/availability", response_model=BookResponse, tags=["📚 Kitoblar"])
def toggle_availability(book_id: int, data: AvailabilityUpdate, db: Session = Depends(get_db)):
    db_book = db.query(DBBook).filter(DBBook.id == book_id).first()
    if not db_book:
        raise HTTPException(status_code=404, detail="Kitob topilmadi")
    
    db_book.available = data.available
    db.commit()
    db.refresh(db_book)
    return db_book

@app.delete("/books/{book_id}", tags=["📚 Kitoblar"])
def delete_book(book_id: int, db: Session = Depends(get_db)):
    db_book = db.query(DBBook).filter(DBBook.id == book_id).first()
    if not db_book:
        raise HTTPException(status_code=404, detail="Kitob topilmadi")
    
    db.delete(db_book)
    db.commit()
    return {"message": "Kitob o'chirildi"}

# ─────────────────────────────────────────────
# 👥 MEMBERS
# ─────────────────────────────────────────────
@app.get("/members", response_model=List[MemberResponse], tags=["👥 Azolar"])
def get_members(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(DBMember).offset(skip).limit(limit).all()

@app.post("/members", response_model=MemberResponse, status_code=201, tags=["👥 Azolar"])
def create_member(member: MemberCreate, db: Session = Depends(get_db)):
    db_member = db.query(DBMember).filter(DBMember.email == member.email).first()
    if db_member:
        raise HTTPException(status_code=400, detail="Email allaqachon ro'yxatdan o'tgan")
    
    new_member = DBMember(**member.model_dump())
    db.add(new_member)
    db.commit()
    db.refresh(new_member)
    return new_member

@app.delete("/members/{member_id}", tags=["👥 Azolar"])
def delete_member(member_id: int, db: Session = Depends(get_db)):
    member = db.query(DBMember).filter(DBMember.id == member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Azo topilmadi")
    db.delete(member)
    db.commit()
    return {"message": "Azo o'chirildi"}

# ─────────────────────────────────────────────
# 🔄 LOANS
# ─────────────────────────────────────────────
@app.get("/loans", response_model=List[LoanResponse], tags=["🔄 Ijaralar"])
def get_loans(active_only: bool = False, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    query = db.query(DBLoan)
    if active_only:
        query = query.filter(DBLoan.return_date == None)
    return query.offset(skip).limit(limit).all()

@app.post("/loans", response_model=LoanResponse, status_code=201, tags=["🔄 Ijaralar"])
def borrow_book(loan: LoanCreate, db: Session = Depends(get_db)):
    book = db.query(DBBook).filter(DBBook.id == loan.book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Kitob topilmadi")
    if not book.available:
        raise HTTPException(status_code=400, detail="Kitob hozirda ijaraga berilgan")
    
    member = db.query(DBMember).filter(DBMember.id == loan.member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Azo topilmadi")
    
    new_loan = DBLoan(book_id=loan.book_id, member_id=loan.member_id)
    db.add(new_loan)
    book.available = False
    
    db.commit()
    db.refresh(new_loan)
    return new_loan

@app.post("/loans/{loan_id}/return", response_model=LoanResponse, tags=["🔄 Ijaralar"])
def return_book(loan_id: int, db: Session = Depends(get_db)):
    loan = db.query(DBLoan).filter(DBLoan.id == loan_id).first()
    if not loan:
        raise HTTPException(status_code=404, detail="Ijara topilmadi")
    if loan.return_date:
        raise HTTPException(status_code=400, detail="Kitob allaqachon qaytarilgan")
    
    loan.return_date = date.today()
    loan.book.available = True
    
    db.commit()
    db.refresh(loan)
    return loan

# ─────────────────────────────────────────────
# 📊 STATS
# ─────────────────────────────────────────────
@app.get("/stats", tags=["📊 Statistika"])
def get_stats(db: Session = Depends(get_db)):
    total_books = db.query(DBBook).count()
    available_books = db.query(DBBook).filter(DBBook.available == True).count()
    total_authors = db.query(DBAuthor).count()
    total_members = db.query(DBMember).count()
    active_loans = db.query(DBLoan).filter(DBLoan.return_date == None).count()
    
    return {
        "books": {
            "total": total_books,
            "available": available_books,
            "borrowed": total_books - available_books
        },
        "authors": {"total": total_authors},
        "members": {"total": total_members},
        "loans": {"active": active_loans}
    }
