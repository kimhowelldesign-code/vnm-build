"""
Test database models and initialization
"""
import pytest
from datetime import datetime
from database.models import (
    ContentMapping,
    LocationProfile,
    ContentStrategy,
    SystemMetrics,
    Base,
    engine
)
from sqlalchemy.orm import sessionmaker

@pytest.fixture
def db_session(test_env):
    """Create a test database session"""
    # Create tables
    Base.metadata.create_all(engine)

    # Create session
    Session = sessionmaker(bind=engine)
    session = Session()

    yield session

    # Cleanup
    session.close()
    Base.metadata.drop_all(engine)

def test_content_mapping_creation(db_session, sample_content):
    """Test creating a content mapping"""
    mapping = ContentMapping(
        local_id=sample_content['post_id'],
        vector_id='vec_123',
        title=sample_content['title'],
        content_type=sample_content['category'],
        climate_zones=sample_content['climate_zones'],
        cities_used=sample_content['cities_used']
    )

    db_session.add(mapping)
    db_session.commit()

    # Verify
    result = db_session.query(ContentMapping).filter_by(local_id='123').first()
    assert result is not None
    assert result.title == sample_content['title']
    assert result.climate_zones == ['humid subtropical']
    assert result.reuse_count == 1

def test_location_profile_creation(db_session, sample_location):
    """Test creating a location profile"""
    profile = LocationProfile(
        city=sample_location['city'],
        state=sample_location['state'],
        lat=sample_location['lat'],
        lng=sample_location['lng'],
        climate_zone='humid subtropical',
        geographic_features=['coastal', 'urban'],
        seasonal_hazards=['hurricanes', 'extreme heat']
    )

    db_session.add(profile)
    db_session.commit()

    # Verify
    result = db_session.query(LocationProfile).filter_by(city='Tampa').first()
    assert result is not None
    assert result.state == 'FL'
    assert result.climate_zone == 'humid subtropical'
    assert 'coastal' in result.geographic_features

def test_content_strategy_logging(db_session):
    """Test logging content strategy decisions"""
    strategy = ContentStrategy(
        city='Tampa',
        state='FL',
        section='emergency',
        category='Emergency Care',
        strategy='reuse_existing',
        similarity_score=0.92,
        source_content_id='vec_123',
        cost_saved=5.0,
        processing_time=0.15
    )

    db_session.add(strategy)
    db_session.commit()

    # Verify
    result = db_session.query(ContentStrategy).filter_by(city='Tampa').first()
    assert result is not None
    assert result.strategy == 'reuse_existing'
    assert result.similarity_score == 0.92
    assert result.success is True

def test_system_metrics_tracking(db_session):
    """Test system metrics tracking"""
    metric = SystemMetrics(
        metric_type='reuse_rate',
        metric_value=0.85,
        period='daily',
        period_start=datetime.utcnow(),
        period_end=datetime.utcnow(),
        metadata={'cities_processed': 10, 'total_content': 50}
    )

    db_session.add(metric)
    db_session.commit()

    # Verify
    result = db_session.query(SystemMetrics).filter_by(metric_type='reuse_rate').first()
    assert result is not None
    assert result.metric_value == 0.85
    assert result.period == 'daily'

def test_content_mapping_repr(sample_content):
    """Test ContentMapping string representation"""
    mapping = ContentMapping(
        local_id=sample_content['post_id'],
        vector_id='vec_123',
        title=sample_content['title'],
        content_type=sample_content['category'],
        cities_used=['Tampa', 'Orlando']
    )

    repr_str = repr(mapping)
    assert 'ContentMapping' in repr_str
    assert 'cities=2' in repr_str
