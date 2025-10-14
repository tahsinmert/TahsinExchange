from sqlalchemy import create_engine, Column, String, Float, Date
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import datetime

Base = declarative_base()
DB_URL = "sqlite:///rates.db"

class Rate(Base):
    __tablename__ = "rates"
    date = Column(Date, primary_key=True)
    base = Column(String)
    currency = Column(String, primary_key=True)
    rate = Column(Float)

engine = create_engine(DB_URL)
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)

def save_rates(base_currency, rates):
    session = Session()
    today = datetime.date.today()
    for curr, val in rates.items():
        r = session.query(Rate).filter_by(date=today, currency=curr).first()
        if not r:
            r = Rate(date=today, base=base_currency, currency=curr, rate=val)
            session.add(r)
    session.commit()
    session.close()

def get_latest_rates():
    session = Session()
    today = datetime.date.today()
    rows = session.query(Rate).filter_by(date=today).all()
    session.close()
    return rows