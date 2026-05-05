

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-3642347ad22c4a5bb6f1732481e5edc3-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3Nzc5NzU0NDgsInAiOnsicm9hIjp7Im5zIjpbIjAxOWRmNzk4LTRjMDEtNzYwYS04NWJjLTcwODI4ZmZjNDIxMSJdfSwicnciOnsibnMiOlsiMDE5ZGY3OTgtNGMwMS03NjBhLTg1YmMtNzA4MjhmZmM0MjExIl19fSwicmlkIjoiZWRmM2YzZmUtMTI2Mi00YTFhLWJlZjgtODY1MzNhNmQ4MmU4In0.CyX7BGBEaYpAVncVDNX5wNvfLhQ_MijoyE4jtjc8VOh7SbFhLzqnhw4yLx0FODgf4Nl1FYZ5hFFFJp2_WjiPBA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

