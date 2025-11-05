"""
Content Manager
Handles content storage, retrieval, and refresh queue management
"""
import hashlib
import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from sentence_transformers import SentenceTransformer
from database.models import SessionLocal, ContentMapping
from dotenv import load_dotenv

load_dotenv()


class ContentManager:
    """
    Manages content storage in vector database and tracks usage
    """

    def __init__(self):
        """Initialize content manager with encoder and database connection"""
        # Load sentence transformer for embeddings
        self.encoder = SentenceTransformer('all-MiniLM-L6-v2')

        # Initialize Pinecone if available
        self.pinecone_available = False
        pinecone_key = os.getenv("PINECONE_API_KEY")

        if pinecone_key and not pinecone_key.startswith('your_'):
            try:
                from pinecone import Pinecone
                pc = Pinecone(api_key=pinecone_key)
                index_name = os.getenv("PINECONE_INDEX_NAME", "vetnearme-content")

                # Check if index exists
                existing_indexes = pc.list_indexes()
                index_names = [idx.name for idx in existing_indexes]

                if index_name in index_names:
                    self.index = pc.Index(index_name)
                    self.pinecone_available = True
                    print(f"✅ Content Manager connected to Pinecone: {index_name}")
                else:
                    print(f"⚠️  Pinecone index '{index_name}' not found. Content storage in mock mode.")
                    self.index = None
            except Exception as e:
                print(f"⚠️  Could not connect to Pinecone: {str(e)}. Content storage in mock mode.")
                self.index = None
        else:
            print("⚠️  Pinecone API key not configured. Content storage in mock mode.")
            self.index = None

    async def store_content(self, content: Dict) -> str:
        """
        Store content with vector embedding

        Args:
            content: Dictionary containing:
                - post_id: WordPress post ID
                - title: Content title
                - content: Content body
                - category: Content category
                - climate_zones: List of applicable climate zones
                - cities_used: List of cities using this content

        Returns:
            Content ID (vector ID)
        """

        # Generate content ID from title and content (for uniqueness)
        full_text = content.get('title', '') + ' ' + content.get('content', '')
        content_id = self._generate_content_id(full_text)

        # Generate embedding from TITLE ONLY (for better semantic matching)
        # Using just the title creates focused embeddings that match search queries better
        embedding_text = content.get('title', '')
        embedding = self.encoder.encode(embedding_text).tolist()

        # Prepare metadata
        post_id = content.get('post_id')
        metadata = {
            'title': content['title'],
            'category': content.get('category', 'general'),
            'climate_zones': content.get('climate_zones', []),
            'cities_used': content.get('cities_used', []),
            'created_at': datetime.utcnow().isoformat(),
            'source': 'vetnearme',
            'post_id': float(post_id) if post_id is not None else None  # Convert to float for Pinecone
        }

        # Debug logging
        print(f"🔍 DEBUG - Storing metadata for {content_id}:")
        print(f"   post_id from content: {content.get('post_id')} (type: {type(content.get('post_id'))})")
        print(f"   post_id in metadata: {metadata.get('post_id')} (type: {type(metadata.get('post_id'))})")

        # Store in Pinecone if available
        if self.pinecone_available and self.index:
            try:
                self.index.upsert([(content_id, embedding, metadata)])
                print(f"✅ Stored content in Pinecone: {content_id}")
            except Exception as e:
                print(f"❌ Error storing in Pinecone: {str(e)}")
        else:
            print(f"📝 Mock mode: Would store content {content_id}")

        # Store mapping in local database
        db = SessionLocal()
        try:
            # Check if mapping already exists
            existing = db.query(ContentMapping).filter_by(
                local_id=content.get('post_id')
            ).first()

            if existing:
                # Update existing mapping
                existing.vector_id = content_id
                existing.title = content['title']
                existing.content_type = content.get('category')
                existing.climate_zones = content.get('climate_zones', [])
                existing.cities_used = content.get('cities_used', [])
                existing.last_updated = datetime.utcnow()
                existing.reuse_count += 1
            else:
                # Create new mapping
                mapping = ContentMapping(
                    local_id=content.get('post_id'),
                    vector_id=content_id,
                    title=content['title'],
                    content_type=content.get('category'),
                    climate_zones=content.get('climate_zones', []),
                    cities_used=content.get('cities_used', [])
                )
                db.add(mapping)

            db.commit()
            print(f"✅ Stored mapping in database: {content.get('post_id')} -> {content_id}")

        except Exception as e:
            db.rollback()
            print(f"❌ Error storing mapping: {str(e)}")
            raise e
        finally:
            db.close()

        return content_id

    async def get_refresh_queue(self, limit: int = 10) -> List[Dict]:
        """
        Get content needing refresh based on age and performance

        Args:
            limit: Maximum number of items to return

        Returns:
            List of content items needing refresh
        """

        db = SessionLocal()
        try:
            # Get articles older than configured age (default 60 days)
            max_age_days = int(os.getenv('MAX_CONTENT_AGE_DAYS', 60))
            min_performance = float(os.getenv('MIN_PERFORMANCE_SCORE', 0.7))

            cutoff_date = datetime.utcnow() - timedelta(days=max_age_days)

            # Query mappings that need refresh
            mappings = db.query(ContentMapping)\
                .filter(
                    ContentMapping.last_updated < cutoff_date,
                    ContentMapping.performance_score < min_performance
                )\
                .order_by(ContentMapping.performance_score.asc())\
                .limit(limit)\
                .all()

            # Format results
            refresh_queue = []
            for mapping in mappings:
                refresh_queue.append({
                    'content_id': mapping.vector_id,
                    'title': mapping.title,
                    'last_updated': mapping.last_updated.isoformat(),
                    'performance_score': mapping.performance_score,
                    'cities_using': mapping.cities_used or []
                })

            return refresh_queue

        finally:
            db.close()

    async def update_content_usage(
        self,
        content_id: str,
        city: str,
        performance_score: Optional[float] = None
    ) -> None:
        """
        Update content usage statistics

        Args:
            content_id: Vector ID of content
            city: City that used this content
            performance_score: Optional performance score to update
        """

        db = SessionLocal()
        try:
            # Find mapping by vector_id
            mapping = db.query(ContentMapping).filter_by(
                vector_id=content_id
            ).first()

            if mapping:
                # Add city to cities_used if not already there
                cities_used = mapping.cities_used or []
                if city not in cities_used:
                    cities_used.append(city)
                    mapping.cities_used = cities_used

                # Increment reuse count
                mapping.reuse_count += 1

                # Update performance score if provided
                if performance_score is not None:
                    mapping.performance_score = performance_score

                # Update timestamp
                mapping.last_updated = datetime.utcnow()

                db.commit()
                print(f"✅ Updated usage for content {content_id}")

        except Exception as e:
            db.rollback()
            print(f"❌ Error updating usage: {str(e)}")
        finally:
            db.close()

    def _generate_content_id(self, content_text: str) -> str:
        """
        Generate unique content ID from text

        Args:
            content_text: Text to generate ID from

        Returns:
            16-character hex ID
        """
        return hashlib.md5(content_text.encode()).hexdigest()[:16]

    async def get_content_stats(self) -> Dict:
        """
        Get content statistics

        Returns:
            Dictionary with content stats
        """

        db = SessionLocal()
        try:
            total_content = db.query(ContentMapping).count()

            # Get most reused content
            most_reused = db.query(ContentMapping)\
                .order_by(ContentMapping.reuse_count.desc())\
                .limit(5)\
                .all()

            # Get climate zone distribution
            from sqlalchemy import func
            climate_dist = db.query(
                func.count(ContentMapping.id)
            ).group_by(ContentMapping.climate_zones).all()

            return {
                'total_content': total_content,
                'most_reused': [
                    {
                        'title': m.title,
                        'reuse_count': m.reuse_count,
                        'cities': len(m.cities_used or [])
                    }
                    for m in most_reused
                ],
                'timestamp': datetime.utcnow().isoformat()
            }

        finally:
            db.close()

    async def delete_content(self, post_id: str) -> bool:
        """
        Delete content from vector database and local mapping

        Args:
            post_id: WordPress post ID

        Returns:
            True if successful, False otherwise
        """

        # Look up vector_id from post_id
        db = SessionLocal()
        try:
            mapping = db.query(ContentMapping).filter_by(
                local_id=post_id
            ).first()

            if not mapping:
                print(f"⚠️  Post not found in database: {post_id}")
                return False

            vector_id = mapping.vector_id

            # Delete from Pinecone if available
            if self.pinecone_available and self.index:
                try:
                    self.index.delete(ids=[vector_id])
                    print(f"✅ Deleted from Pinecone: {vector_id}")
                except Exception as e:
                    print(f"❌ Error deleting from Pinecone: {str(e)}")
                    db.close()
                    return False

            # Delete from local database
            db.delete(mapping)
            db.commit()
            print(f"✅ Deleted mapping from database: {post_id} -> {vector_id}")
            return True

        except Exception as e:
            db.rollback()
            print(f"❌ Error deleting content: {str(e)}")
            return False
        finally:
            db.close()
