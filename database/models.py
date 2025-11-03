"""
SQLAlchemy Database Models
Manages metadata for content mappings and location profiles
"""
from sqlalchemy import create_engine, Column, String, Float, DateTime, JSON, Integer, Text, Boolean
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime
import os

Base = declarative_base()

class ContentMapping(Base):
    """
    Maps local WordPress content to vector database entries
    Tracks content reuse and performance metrics
    """
    __tablename__ = 'content_mappings'

    id = Column(Integer, primary_key=True, autoincrement=True)
    local_id = Column(String(100), unique=True, index=True, nullable=False)  # WordPress post ID
    vector_id = Column(String(100), unique=True, index=True, nullable=False)  # Pinecone vector ID
    title = Column(String(500), nullable=False)
    content_type = Column(String(100))  # emergency, seasonal, preventive, etc.
    category = Column(String(100))  # Category taxonomy
    climate_zones = Column(JSON)  # List of applicable climate zones
    cities_used = Column(JSON)  # List of cities using this content
    performance_score = Column(Float, default=0.8)  # SEO/engagement performance
    reuse_count = Column(Integer, default=1)  # How many times reused
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_refreshed = Column(DateTime)  # Last SEO refresh date

    def __repr__(self):
        return f"<ContentMapping(title='{self.title}', cities={len(self.cities_used or [])})>"

class LocationProfile(Base):
    """
    Stores detailed location profiles for content matching
    Includes climate, geography, and hazard information
    """
    __tablename__ = 'location_profiles'

    id = Column(Integer, primary_key=True, autoincrement=True)
    city = Column(String(100), nullable=False)
    state = Column(String(2), nullable=False)
    lat = Column(Float, nullable=False)
    lng = Column(Float, nullable=False)
    climate_zone = Column(String(100))  # humid subtropical, desert, continental, etc.
    climate_details = Column(JSON)  # Temperature ranges, humidity, etc.
    geographic_features = Column(JSON)  # coastal, mountainous, urban, etc.
    seasonal_hazards = Column(JSON)  # hurricanes, extreme heat, snow, etc.
    year_round_hazards = Column(JSON)  # allergens, wildlife, etc.
    population = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<LocationProfile(city='{self.city}', state='{self.state}', climate='{self.climate_zone}')>"

class ContentStrategy(Base):
    """
    Logs content strategy decisions for analytics and optimization
    """
    __tablename__ = 'content_strategies'

    id = Column(Integer, primary_key=True, autoincrement=True)
    city = Column(String(100), nullable=False)
    state = Column(String(2), nullable=False)
    section = Column(String(100))  # emergency, seasonal, etc.
    category = Column(String(100))
    strategy = Column(String(50))  # reuse_existing, localize_content, generate_new
    similarity_score = Column(Float)
    source_content_id = Column(String(100))  # Vector ID of source content
    cost_saved = Column(Float)  # Estimated cost savings
    processing_time = Column(Float)  # Time taken in seconds
    created_at = Column(DateTime, default=datetime.utcnow)
    success = Column(Boolean, default=True)
    error_message = Column(Text)

    def __repr__(self):
        return f"<ContentStrategy(city='{self.city}', strategy='{self.strategy}', score={self.similarity_score})>"

class SystemMetrics(Base):
    """
    Tracks system-wide metrics for monitoring
    """
    __tablename__ = 'system_metrics'

    id = Column(Integer, primary_key=True, autoincrement=True)
    metric_type = Column(String(50))  # reuse_rate, cost_savings, api_latency, etc.
    metric_value = Column(Float)
    period = Column(String(20))  # daily, weekly, monthly
    period_start = Column(DateTime)
    period_end = Column(DateTime)
    metric_metadata = Column(JSON)  # Renamed from 'metadata' to avoid SQLAlchemy reserved name
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<SystemMetrics(type='{self.metric_type}', value={self.metric_value})>"

# Database initialization
def get_database_url():
    """Get database URL from environment or use default SQLite"""
    db_url = os.getenv('DATABASE_URL')
    if not db_url:
        # Default to SQLite in the database directory
        db_dir = os.path.dirname(os.path.abspath(__file__))
        db_path = os.path.join(db_dir, 'vetnearme.db')
        db_url = f'sqlite:///{db_path}'
    return db_url

# Create engine and session
engine = create_engine(get_database_url(), echo=False)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(engine)
    print("✅ Database tables created successfully")

def get_db():
    """Get database session (for dependency injection)"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

if __name__ == "__main__":
    print("🚀 Initializing database...")
    init_db()
    print(f"📊 Database URL: {get_database_url()}")

    # Test connection
    db = SessionLocal()
    try:
        # Try a simple query
        count = db.query(ContentMapping).count()
        print(f"✅ Database connection successful")
        print(f"📝 Content mappings in database: {count}")
    except Exception as e:
        print(f"❌ Database error: {str(e)}")
    finally:
        db.close()
