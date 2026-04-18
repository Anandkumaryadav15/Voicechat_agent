from sqlalchemy import Column, Integer, String, Float, DateTime
import datetime
from .database import Base

class CallLog(Base):
    __tablename__ = "call_logs"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, index=True, nullable=False)
    transcript = Column(String, nullable=True)
    sentiment_score = Column(Float, nullable=True) # TextBlob sentiment ranges from -1.0 to 1.0
    duration_seconds = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
