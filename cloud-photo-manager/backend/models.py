from sqlalchemy import Column, Integer, String, DateTime # type: ignore
from datetime import datetime
from .database import Base

class Image(Base):
    __tablename__ = "images"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, unique=True, index=True)
    s3_key = Column(String, unique=True)
    upload_date = Column(DateTime, default=datetime.utcnow)
    file_size = Column(Integer)
    content_type = Column(String)
