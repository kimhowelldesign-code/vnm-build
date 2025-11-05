"""
Vector Search Module
Uses sentence transformers and Pinecone for semantic content similarity search
"""
from typing import List, Dict, Optional
import os
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv

load_dotenv()


class VectorSearcher:
    """
    Searches vector database for similar content based on location and category
    """

    # Climate zone mappings (same as LocationProfiler for consistency)
    CLIMATE_ZONES = {
        'FL': 'humid subtropical', 'GA': 'humid subtropical', 'AL': 'humid subtropical',
        'LA': 'humid subtropical', 'TX': 'humid subtropical', 'SC': 'humid subtropical',
        'NC': 'humid subtropical', 'AZ': 'hot desert', 'NV': 'hot desert',
        'NM': 'hot desert', 'CA': 'mediterranean', 'OR': 'oceanic',
        'WA': 'oceanic', 'ID': 'continental', 'MT': 'continental',
        'WY': 'continental', 'CO': 'continental', 'UT': 'continental',
        'ND': 'continental', 'SD': 'continental', 'NE': 'continental',
        'KS': 'continental', 'OK': 'continental', 'MN': 'continental',
        'WI': 'continental', 'MI': 'continental', 'IL': 'continental',
        'IN': 'continental', 'OH': 'continental', 'IA': 'continental',
        'MO': 'continental', 'AR': 'humid subtropical', 'MS': 'humid subtropical',
        'TN': 'humid subtropical', 'KY': 'humid subtropical', 'VA': 'humid subtropical',
        'WV': 'humid subtropical', 'MD': 'humid subtropical', 'DE': 'humid subtropical',
        'PA': 'humid continental', 'NJ': 'humid continental', 'NY': 'humid continental',
        'CT': 'humid continental', 'RI': 'humid continental', 'MA': 'humid continental',
        'VT': 'humid continental', 'NH': 'humid continental', 'ME': 'humid continental',
    }

    def __init__(self):
        """Initialize the vector searcher with embedding model"""
        # Load sentence transformer model
        self.encoder = SentenceTransformer('all-MiniLM-L6-v2')

        # Initialize Pinecone (only if API key is available)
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
                    print(f"✅ Connected to Pinecone index: {index_name}")
                else:
                    print(f"⚠️  Pinecone index '{index_name}' not found. Using mock mode.")
                    self.index = None
            except Exception as e:
                print(f"⚠️  Could not connect to Pinecone: {str(e)}. Using mock mode.")
                self.index = None
        else:
            print("⚠️  Pinecone API key not configured. Using mock mode.")
            self.index = None

    def search(
        self,
        location: Dict,
        section: str,
        category: Optional[str] = None,
        limit: int = 10
    ) -> List[Dict]:
        """
        Search for similar content based on location profile

        Args:
            location: Dict with city, state, lat, lng
            section: Content section (emergency, seasonal, etc.)
            category: Optional category filter
            limit: Maximum number of results

        Returns:
            List of matching content with similarity scores
        """

        # Build search query
        query_text = self._build_query(location, section, category)

        # Generate embedding for the query
        query_embedding = self.encoder.encode(query_text).tolist()

        # Search Pinecone if available, otherwise return mock results
        if self.pinecone_available and self.index:
            return self._search_pinecone(query_embedding, category, limit)
        else:
            return self._mock_search(location, section, category, limit)

    def _build_query(self, location: Dict, section: str, category: Optional[str] = None) -> str:
        """
        Build search query from location and section

        Args:
            location: Location dictionary
            section: Content section
            category: Optional keyword/topic (prioritized when provided)

        Returns:
            Query string for embedding
        """

        # If category (keyword) is provided, use it as the primary search term
        # This matches against title-only embeddings better
        if category:
            # Use keyword as primary query for better title matching
            return category

        # If no keyword, fall back to section-based search
        state = location.get('state', '')
        climate = self.CLIMATE_ZONES.get(state, 'temperate')

        # Build query parts
        query_parts = [
            section,
            climate,
            f"{location.get('city')} {location.get('state')}"
        ]

        # Filter out empty strings
        query = ' '.join(filter(None, query_parts))

        return query

    def _search_pinecone(
        self,
        query_embedding: List[float],
        category: Optional[str],
        limit: int
    ) -> List[Dict]:
        """
        Search Pinecone vector database

        Args:
            query_embedding: Query vector
            category: Optional category filter
            limit: Max results

        Returns:
            List of results with similarity scores
        """

        try:
            # Build filter
            filter_dict = {}
            # Note: category is the keyword, not the WP category, so don't filter by it
            # The semantic search will handle keyword matching via embeddings

            # Query Pinecone
            results = self.index.query(
                vector=query_embedding,
                filter=None,  # Don't filter - let vector similarity do the work
                top_k=limit,
                include_metadata=True
            )

            # Format results
            formatted_results = []
            for match in results.matches:
                # Debug: Print metadata to see what Pinecone has
                print(f"🔍 DEBUG - Pinecone metadata for {match.id}:")
                print(f"   Available keys: {list(match.metadata.keys())}")
                print(f"   post_id value: {match.metadata.get('post_id')}")

                # Convert post_id from float back to int
                post_id = match.metadata.get('post_id')
                if post_id is not None:
                    post_id = int(post_id)

                result_dict = {
                    'content_id': match.id,
                    'post_id': post_id,  # WordPress post ID for retrieval
                    'similarity': match.score,
                    'title': match.metadata.get('title'),
                    'category': match.metadata.get('category'),
                    'cities_used': match.metadata.get('cities_used', []),
                    'climate_zones': match.metadata.get('climate_zones', [])
                }
                print(f"   Result dict post_id: {result_dict['post_id']} (type: {type(result_dict['post_id'])})")
                formatted_results.append(result_dict)

            print(f"🔍 DEBUG - Returning {len(formatted_results)} results")
            print(f"   First result post_id: {formatted_results[0]['post_id'] if formatted_results else 'N/A'}")
            return formatted_results

        except Exception as e:
            print(f"❌ Error searching Pinecone: {str(e)}")
            return []

    def _mock_search(
        self,
        location: Dict,
        section: str,
        category: Optional[str],
        limit: int
    ) -> List[Dict]:
        """
        Return mock search results for testing without Pinecone

        Args:
            location: Location dictionary
            section: Content section
            category: Optional category
            limit: Max results

        Returns:
            Mock results with realistic similarity scores
        """

        # Get climate zone
        state = location.get('state', '')
        climate = self.CLIMATE_ZONES.get(state, 'temperate')

        # Generate mock results based on climate similarity
        mock_results = []

        # Simulate finding similar content in same climate zone
        if climate == 'humid subtropical':
            # High similarity for similar climate cities
            mock_results.append({
                'content_id': 'mock_001',
                'similarity': 0.92,
                'title': f'{section.title()} Pet Care in Similar Climate',
                'category': category or section,
                'cities_used': ['Tampa', 'Orlando', 'Jacksonville'],
                'climate_zones': ['humid subtropical']
            })
            mock_results.append({
                'content_id': 'mock_002',
                'similarity': 0.87,
                'title': f'{section.title()} Veterinary Services',
                'category': category or section,
                'cities_used': ['Miami', 'Atlanta'],
                'climate_zones': ['humid subtropical']
            })
        elif climate == 'hot desert':
            mock_results.append({
                'content_id': 'mock_003',
                'similarity': 0.89,
                'title': f'{section.title()} Care in Desert Climate',
                'category': category or section,
                'cities_used': ['Phoenix', 'Las Vegas'],
                'climate_zones': ['hot desert']
            })
        elif climate == 'continental':
            mock_results.append({
                'content_id': 'mock_004',
                'similarity': 0.85,
                'title': f'{section.title()} Pet Services in Continental Climate',
                'category': category or section,
                'cities_used': ['Boise', 'Madison', 'Denver'],
                'climate_zones': ['continental']
            })

        # Add a moderate similarity result from different climate
        mock_results.append({
            'content_id': 'mock_005',
            'similarity': 0.68,
            'title': f'{section.title()} Veterinary Guide',
            'category': category or section,
            'cities_used': ['Seattle', 'Portland'],
            'climate_zones': ['oceanic']
        })

        # Add a low similarity result
        mock_results.append({
            'content_id': 'mock_006',
            'similarity': 0.45,
            'title': f'General {section.title()} Information',
            'category': category or section,
            'cities_used': ['Various'],
            'climate_zones': ['temperate']
        })

        # Return up to limit results
        return mock_results[:limit]

    def get_embedding(self, text: str) -> List[float]:
        """
        Generate embedding vector for text

        Args:
            text: Text to embed

        Returns:
            Embedding vector
        """
        return self.encoder.encode(text).tolist()

    def calculate_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate similarity between two texts

        Args:
            text1: First text
            text2: Second text

        Returns:
            Similarity score (0-1)
        """
        from sklearn.metrics.pairwise import cosine_similarity
        import numpy as np

        embedding1 = self.encoder.encode(text1)
        embedding2 = self.encoder.encode(text2)

        # Calculate cosine similarity
        similarity = cosine_similarity(
            embedding1.reshape(1, -1),
            embedding2.reshape(1, -1)
        )[0][0]

        return float(similarity)
